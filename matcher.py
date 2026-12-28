"""Auto-Match scoring engine with rule-based overlap and optional Gemini semantic boost."""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any

STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "if", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "near", "is", "are", "was", "were", "be", "been",
    "my", "me", "i", "it", "its", "this", "that", "these", "those", "found", "lost",
    "item", "please", "help", "left", "dropped", "picked", "up", "inside", "outside",
    "some", "someone", "around", "about", "after", "before", "during", "very", "just",
    "has", "have", "had", "into", "onto", "over", "under", "next", "back", "small",
    "big", "new", "old", "also", "one", "two", "got", "misplaced", "missing",
}

MATCH_THRESHOLD = 60

# Optional cache dictionary for Gemini batch calls (keyed by hash) to avoid redundant API calls
_GEMINI_CACHE: dict[str, dict[int, tuple[int, str]]] = {}


def tokenize(text: str) -> set[str]:
    """Tokenize title/description text, lowercasing and filtering stop words."""
    if not text:
        return set()
    cleaned = re.sub(r"[^a-zA-Z0-9\-]+", " ", text.lower())
    tokens: set[str] = set()
    for raw in cleaned.split():
        # Strip leading/trailing hyphens
        tok = raw.strip("-")
        if len(tok) < 2 or tok in STOP_WORDS:
            continue
        tokens.add(tok)
        # Split hyphenated model numbers/terms (e.g. fx-991ex -> fx, 991ex)
        if "-" in tok:
            for part in tok.split("-"):
                if len(part) >= 2 and part not in STOP_WORDS:
                    tokens.add(part)
    return tokens


def compute_rule_score(post_a: dict[str, Any], post_b: dict[str, Any]) -> dict[str, Any]:
    """Compute weighted rule-based similarity (0–100) between two posts.

    Weights:
    - Category Match: +40 points
    - Location Match: +30 points
    - Keyword Overlap (title + description, stop words ignored): up to +30 points
    """
    score = 0
    reasons: list[str] = []

    cat_match = post_a.get("category", "").strip().lower() == post_b.get("category", "").strip().lower()
    if cat_match and post_a.get("category"):
        score += 40
        reasons.append("Same category (+40)")

    loc_match = post_a.get("location", "").strip().lower() == post_b.get("location", "").strip().lower()
    if loc_match and post_a.get("location"):
        score += 30
        reasons.append("Same location (+30)")

    tokens_a = tokenize(f"{post_a.get('title', '')} {post_a.get('description', '')}")
    tokens_b = tokenize(f"{post_b.get('title', '')} {post_b.get('description', '')}")

    kw_score = 0
    shared: list[str] = []
    if tokens_a and tokens_b:
        intersection = tokens_a & tokens_b
        union = tokens_a | tokens_b
        shared = sorted(intersection)
        if intersection:
            # Blend coverage of the shorter text and Jaccard similarity for natural scoring
            min_len = min(len(tokens_a), len(tokens_b))
            coverage = len(intersection) / max(1, min_len)
            jaccard = len(intersection) / max(1, len(union))
            blended = (0.65 * coverage) + (0.35 * jaccard)
            kw_score = min(30, round(blended * 30))
            if kw_score > 0:
                preview = ", ".join(shared[:4])
                reasons.append(f"Keywords: {preview} (+{kw_score})")

    score = min(100, score + kw_score)
    return {
        "score": int(score),
        "rule_score": int(score),
        "gemini_score": None,
        "category_match": cat_match,
        "location_match": loc_match,
        "shared_keywords": shared,
        "reasons": reasons,
        "semantic_note": None,
    }


def _cache_key(
    target_post: dict[str, Any],
    candidates: list[dict[str, Any]],
    api_key: str,
) -> str:
    payload = {
        "key_hash": hashlib.sha256(api_key.encode("utf-8")).hexdigest()[:12],
        "target": {
            "id": target_post.get("id"),
            "title": target_post.get("title"),
            "cat": target_post.get("category"),
            "loc": target_post.get("location"),
            "desc": target_post.get("description"),
        },
        "cands": [
            {
                "id": c.get("id"),
                "title": c.get("title"),
                "cat": c.get("category"),
                "loc": c.get("location"),
                "desc": c.get("description"),
            }
            for c in candidates
        ],
    }
    raw = json.dumps(payload, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _call_gemini_semantic_scores(
    target_post: dict[str, Any],
    candidates: list[dict[str, Any]],
    api_key: str,
) -> dict[int, tuple[int, str]]:
    """Batch-score candidates against target_post using Gemini 2.5 Flash.

    Returns mapping: {candidate_post_id: (semantic_score_0_100, short_reason)}.
    Gracefully returns {} on any error.
    """
    if not api_key or not api_key.strip() or not candidates:
        return {}

    key = _cache_key(target_post, candidates, api_key.strip())
    if key in _GEMINI_CACHE:
        return _GEMINI_CACHE[key]

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key.strip())

        target_summary = {
            "type": target_post.get("post_type"),
            "title": target_post.get("title"),
            "category": target_post.get("category"),
            "location": target_post.get("location"),
            "description": target_post.get("description"),
        }
        cand_summaries = [
            {
                "id": c.get("id"),
                "title": c.get("title"),
                "category": c.get("category"),
                "location": c.get("location"),
                "description": c.get("description"),
            }
            for c in candidates[:20]  # cap prompt size cleanly
        ]

        prompt = (
            "You are an AI matching assistant for a college campus Lost & Found board.\n"
            "Compare the TARGET item against each CANDIDATE item of the opposite type.\n"
            "Recognize synonyms and related terms (e.g. 'earbuds' <-> 'AirPods'/'Airdopes', "
            "'power bank' <-> 'portable charger', 'flask' <-> 'bottle', 'spectacles' <-> 'glasses', "
            "'calc' <-> 'calculator', 'notebook' <-> 'register').\n"
            "Score how likely each candidate is the SAME physical item on a 0–100 integer scale.\n"
            "Consider brand/color/synonyms, category, and campus location.\n"
            "Return ONLY a JSON array of objects, each with keys: "
            '"id" (int), "score" (int 0-100), "reason" (short string under 12 words).\n\n'
            f"TARGET: {json.dumps(target_summary)}\n"
            f"CANDIDATES: {json.dumps(cand_summaries)}"
        )

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.1,
            ),
        )

        text = (response.text or "").strip()
        # Strip accidental markdown code fences if present
        if text.startswith("```"):
            text = re.sub(r"^```(?:json)?\s*", "", text)
            text = re.sub(r"\s*```$", "", text)

        parsed = json.loads(text)
        if not isinstance(parsed, list):
            return {}

        result: dict[int, tuple[int, str]] = {}
        valid_ids = {int(c["id"]) for c in cand_summaries if c.get("id") is not None}
        for entry in parsed:
            if not isinstance(entry, dict):
                continue
            try:
                cid = int(entry.get("id"))
                sc = max(0, min(100, int(round(float(entry.get("score", 0))))))
                rsn = str(entry.get("reason", "")).strip()[:100]
                if cid in valid_ids:
                    result[cid] = (sc, rsn)
            except (TypeError, ValueError):
                continue

        _GEMINI_CACHE[key] = result
        return result
    except Exception:
        # Gracefully fall back to rule-based scoring on quota/network/key issues
        return {}


def find_matches(
    target_post: dict[str, Any],
    all_open_posts: list[dict[str, Any]],
    threshold: int = MATCH_THRESHOLD,
    gemini_api_key: str | None = None,
    use_gemini: bool = True,
) -> list[dict[str, Any]]:
    """Find open opposite-type posts matching target_post with score >= threshold.

    Returns list sorted by descending score, each item:
    {"post": candidate_dict, "score": int, "rule_score": int, "gemini_score": int|None,
     "reasons": list[str], "semantic_note": str|None, "used_gemini": bool}
    """
    target_type = str(target_post.get("post_type", "")).lower()
    opposite_type = "found" if target_type == "lost" else "lost"
    target_id = target_post.get("id")

    candidates = [
        p
        for p in all_open_posts
        if str(p.get("post_type", "")).lower() == opposite_type
        and str(p.get("status", "open")).lower() == "open"
        and p.get("id") != target_id
    ]
    if not candidates:
        return []

    gemini_scores: dict[int, tuple[int, str]] = {}
    if use_gemini and gemini_api_key and gemini_api_key.strip():
        gemini_scores = _call_gemini_semantic_scores(target_post, candidates, gemini_api_key)

    matches: list[dict[str, Any]] = []
    for cand in candidates:
        details = compute_rule_score(target_post, cand)
        final_score = details["rule_score"]
        semantic_note = None
        g_score = None
        used_gemini = False

        cid = cand.get("id")
        if cid in gemini_scores:
            g_score, g_reason = gemini_scores[cid]
            used_gemini = True
            # Combine rule-based score and Gemini semantic similarity so true synonyms
            # (e.g., "earbuds" <-> "AirPods") are boosted accurately without false noise.
            if g_score >= details["rule_score"]:
                final_score = int(round(0.35 * details["rule_score"] + 0.65 * g_score))
                # If Gemini is highly confident, preserve strong semantic match signal
                if g_score >= 80:
                    final_score = max(final_score, min(98, g_score - 2))
            else:
                final_score = int(round(0.65 * details["rule_score"] + 0.35 * g_score))
            if g_reason:
                semantic_note = g_reason

        final_score = max(0, min(100, int(final_score)))
        if final_score >= threshold:
            matches.append(
                {
                    "post": cand,
                    "score": final_score,
                    "rule_score": details["rule_score"],
                    "gemini_score": g_score,
                    "category_match": details["category_match"],
                    "location_match": details["location_match"],
                    "shared_keywords": details["shared_keywords"],
                    "reasons": details["reasons"],
                    "semantic_note": semantic_note,
                    "used_gemini": used_gemini,
                }
            )

    matches.sort(key=lambda m: m["score"], reverse=True)
    return matches
