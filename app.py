"""CampusFind — Modern Campus Lost & Found Board with Auto-Match.

Run with:
    streamlit run app.py
"""

from __future__ import annotations

import html
import os
import random
import re
import time
import urllib.parse
from datetime import date, datetime, timezone
from typing import Any

import streamlit as st

import db
import matcher
import theme

# ---------------------------------------------------------------------------
# App Configuration & DB Init
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="CampusFind — Campus Lost & Found",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

db.init_db()

CATEGORY_ICONS = {
    "ID Card": "🪪",
    "Electronics": "🎧",
    "Keys": "🔑",
    "Notebook/Books": "📓",
    "Bottle/Bag": "🧴",
    "Wallet": "👛",
    "Other": "📦",
}

OTP_TTL_SECONDS = 120  # 2 minutes


def _default_gemini_key() -> str:
    env_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if env_key:
        return env_key
    try:
        return str(st.secrets.get("GEMINI_API_KEY", "")).strip()
    except Exception:
        return ""


def _init_session_state() -> None:
    defaults: dict[str, Any] = {
        "dark_mode": True,
        "user": None,
        "otp_code": None,
        "otp_expires_at": None,
        "otp_pending_user": None,
        "gemini_api_key": _default_gemini_key(),
        "last_submission_result": None,
        "report_form_version": 0,
        "auth_prefill_name": "",
        "auth_prefill_campus": "Main Campus",
        "auth_prefill_mobile": "",
        "last_nav_section": "lost",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def _esc(text: Any) -> str:
    return html.escape(str(text or ""))


def _html(markup: str) -> None:
    """Render raw HTML safely without Markdown treating indented lines as code blocks."""
    cleaned = "\n".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def _initials(name: str) -> str:
    parts = [p for p in (name or "S").strip().split() if p]
    if len(parts) >= 2:
        return (parts[0][0] + parts[-1][0]).upper()
    return parts[0][:2].upper() if parts else "CF"


def _format_rel_time(ts_str: str) -> str:
    if not ts_str:
        return "just now"
    try:
        dt = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
        delta = int((datetime.now(timezone.utc) - dt).total_seconds())
        if delta < 60:
            return "just now"
        if delta < 3600:
            return f"{delta // 60}m ago"
        if delta < 86400:
            return f"{delta // 3600}h ago"
        return f"{delta // 86400}d ago"
    except ValueError:
        return ts_str[:10]


def _normalize_mobile(raw: str) -> str | None:
    digits = re.sub(r"\D", "", raw or "")
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if len(digits) == 10 and digits.isdigit():
        return digits
    return None


def _whatsapp_link(mobile: str, item_title: str, other_name: str, post_type: str) -> str:
    digits = _normalize_mobile(mobile) or re.sub(r"\D", "", mobile or "")
    role_note = (
        f"my approved claim for your Found item '{item_title}'"
        if post_type == "found"
        else f"the Lost item '{item_title}' you reported"
    )
    msg = (
        f"Hi {other_name}! I'm reaching out from CampusFind regarding {role_note}. "
        "When and where on campus can we meet for handover?"
    )
    return f"https://wa.me/91{digits}?text={urllib.parse.quote(msg)}"


def _send_sms_otp_hook(mobile: str, otp: str) -> None:
    """Placeholder hook for production SMS gateways (Twilio / Fast2SMS).

    # --- Twilio Example ---
    # from twilio.rest import Client
    # client = Client(os.environ["TWILIO_SID"], os.environ["TWILIO_AUTH_TOKEN"])
    # client.messages.create(
    #     body=f"Your CampusFind OTP is {otp}. Valid for 2 minutes.",
    #     from_=os.environ["TWILIO_FROM_NUMBER"],
    #     to=f"+91{mobile}",
    # )
    #
    # --- Fast2SMS Example ---
    # import requests
    # requests.post(
    #     "https://www.fast2sms.com/dev/bulkV2",
    #     headers={"authorization": os.environ["FAST2SMS_API_KEY"]},
    #     json={"variables_values": otp, "route": "otp", "numbers": mobile},
    #     timeout=10,
    # )
    """
    _ = (mobile, otp)


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------


def _toggle_theme() -> None:
    st.session_state.dark_mode = not st.session_state.dark_mode


def _render_top_theme_bar() -> None:
    """Always-visible top-right Light/Dark switcher (works even with sidebar collapsed)."""
    left_col, right_col = st.columns([5.2, 1.3], vertical_alignment="center")
    with left_col:
        mode_name = "Deep Pine & Sage" if st.session_state.dark_mode else "Warm Linen & Teal"
        _html(
            f'<div class="cf-topbar-brand">'
            f'<span class="cf-topbar-dot"></span>'
            f'<span class="cf-topbar-title">CampusFind</span>'
            f'<span class="cf-topbar-mode">· {mode_name}</span>'
            f'</div>'
        )
    with right_col:
        btn_label = "☀️ Light Mode" if st.session_state.dark_mode else "🌙 Dark Mode"
        st.button(
            btn_label,
            key="theme_switch_top",
            on_click=_toggle_theme,
            use_container_width=True,
            help="Switch between Dark and Light mode.",
        )


def _render_sidebar() -> None:
    with st.sidebar:
        _html(
            """
            <div class="cf-brand">
                <div class="cf-brand-icon">✦</div>
                <div>
                    <div class="cf-brand-name">CampusFind</div>
                    <div class="cf-brand-tag">Smart Lost &amp; Found</div>
                </div>
            </div>
            """
        )
        st.divider()

        # Dual Theme indicator (quick switch lives in top-right corner)
        mode_name = "Deep Pine & Sage (Dark)" if st.session_state.dark_mode else "Warm Linen & Teal (Light)"
        st.caption(f"Theme · **{mode_name}**")
        st.button(
            "☀️ Switch to Light Mode" if st.session_state.dark_mode else "🌙 Switch to Dark Mode",
            key="theme_switch_sidebar",
            on_click=_toggle_theme,
            use_container_width=True,
        )

        st.divider()

        # Optional Gemini API Key
        st.markdown("**AI Semantic Match**")
        api_key = st.text_input(
            "Gemini API Key (optional)",
            value=st.session_state.gemini_api_key,
            type="password",
            placeholder="AIza... for synonym boost",
            help="Enables gemini-2.5-flash to match synonyms like 'earbuds' ↔ 'AirPods' or 'power bank' ↔ 'charger'.",
        )
        st.session_state.gemini_api_key = api_key.strip()
        if st.session_state.gemini_api_key:
            st.caption("● Gemini 2.5 Flash semantic boost ON")
        else:
            st.caption("● Rule engine active (Category + Spot + Keywords)")

        st.divider()

        # Demo Controls
        st.markdown("**Hackathon Demo Kit**")
        if st.button("Load Demo Data", use_container_width=True, type="primary"):
            count, msg = db.load_demo_data()
            if count > 0:
                st.toast(msg, icon="✨")
                st.rerun()
            else:
                st.toast("Demo cards refreshed with updated visuals!", icon="🎨")
                st.rerun()
        st.caption("10 campus items · 3 built-in Auto-Match pairs")

        # User Profile Card + Logout
        if st.session_state.user:
            u = st.session_state.user
            pending_cnt = db.count_pending_incoming_claims(u["id"])
            saved_cnt = len(db.get_bookmark_ids(u["id"]))
            st.divider()
            _html(
                f"""
                <div class="cf-profile-card">
                    <div class="cf-avatar">{_esc(_initials(u['full_name']))}</div>
                    <div>
                        <div class="cf-profile-name">{_esc(u['full_name'])}</div>
                        <div class="cf-profile-sub">{_esc(u['campus'])}</div>
                        <div class="cf-profile-sub">+91 {_esc(u['mobile'])} · ★ {saved_cnt} saved</div>
                    </div>
                </div>
                """
            )
            if pending_cnt > 0:
                st.warning(f"{pending_cnt} claim(s) waiting for your review")
            if st.button("Sign Out", use_container_width=True):
                st.session_state.user = None
                st.session_state.otp_code = None
                st.session_state.otp_expires_at = None
                st.session_state.otp_pending_user = None
                st.session_state.last_submission_result = None
                st.rerun()


# ---------------------------------------------------------------------------
# Auth Gate — Modern Split Showcase
# ---------------------------------------------------------------------------


def _render_auth_gate() -> None:
    kpis = db.get_kpi_counts()
    left, right = st.columns([1.15, 0.95], gap="large")

    with left:
        _html(
            f"""
            <div class="cf-auth-showcase">
                <div class="cf-hero-eyebrow"><span class="cf-live-dot"></span> LIVE CAMPUS NETWORK</div>
                <div class="cf-auth-headline">
                    Lost it on campus?<br>
                    <span class="cf-hero-accent">Match it in seconds.</span>
                </div>
                <p style="font-size:0.96rem;color:var(--cf-muted);margin:0;max-width:460px;line-height:1.55;">
                    A modern Lost &amp; Found hub built for college campuses. Post an item once and let Auto-Match pair Lost &amp; Found reports automatically.
                </p>
                <div class="cf-feature-list">
                    <div class="cf-feature-item">
                        <div class="cf-feature-ico">⚡</div>
                        <div>
                            <div class="cf-feature-t">Instant Auto-Match Engine</div>
                            <div class="cf-feature-d">Weighted Category, Location &amp; Keyword scoring with optional Gemini synonym AI.</div>
                        </div>
                    </div>
                    <div class="cf-feature-item">
                        <div class="cf-feature-ico">🛡️</div>
                        <div>
                            <div class="cf-feature-t">Anti-Fake Claim Verification</div>
                            <div class="cf-feature-d">Finders set a secret question so only the real owner can claim an item.</div>
                        </div>
                    </div>
                    <div class="cf-feature-item">
                        <div class="cf-feature-ico">💬</div>
                        <div>
                            <div class="cf-feature-t">1-Tap WhatsApp Handover</div>
                            <div class="cf-feature-d">Once approved, unlock a direct WhatsApp message and mark the item Reunited.</div>
                        </div>
                    </div>
                </div>
                <div class="cf-preview-match">
                    <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;">
                        <span style="font-size:0.74rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;color:var(--cf-muted);">Live Match Example</span>
                        <span class="cf-badge cf-badge-match">🔥 93% MATCH</span>
                    </div>
                    <div style="font-weight:700;font-size:0.94rem;color:var(--cf-text);margin-top:6px;">
                        Casio fx-991EX Calculator ↔ Lab Block Room 304
                    </div>
                    <div class="cf-score-track">
                        <div class="cf-score-fill" style="width:93%;"></div>
                    </div>
                    <div class="cf-reason-chips">
                        <span class="cf-reason-chip">Category +40</span>
                        <span class="cf-reason-chip">Location +30</span>
                        <span class="cf-reason-chip">Keywords +23</span>
                        <span class="cf-reason-chip">{kpis['active_lost'] + kpis['active_found']} active items</span>
                    </div>
                </div>
            </div>
            """
        )

    with right:
        step2 = bool(st.session_state.otp_code and st.session_state.otp_pending_user)
        with st.container(border=True):
            _html(
                f"""
                <div style="margin-bottom:6px;">
                    <div class="cf-steps">
                        <span class="cf-step {'cf-step-active' if not step2 else ''}">1 · Details</span>
                        <span style="color:var(--cf-muted);font-size:0.8rem;">→</span>
                        <span class="cf-step {'cf-step-active' if step2 else ''}">2 · Verify OTP</span>
                    </div>
                    <h3 style="margin:6px 0 4px 0;font-size:1.45rem;font-weight:800;">Welcome to CampusFind</h3>
                    <p style="margin:0 0 12px 0;font-size:0.86rem;color:var(--cf-muted);">
                        Quick student sign-in using a 6-digit Demo OTP. No password required.
                    </p>
                </div>
                """
            )

            pending = st.session_state.otp_pending_user
            default_name = pending["full_name"] if pending else st.session_state.auth_prefill_name
            default_campus = pending["campus"] if pending else st.session_state.auth_prefill_campus
            default_mobile = pending["mobile"] if pending else st.session_state.auth_prefill_mobile

            full_name = st.text_input(
                "Full Name",
                value=default_name,
                placeholder="e.g., Rahul Deshmukh",
            )
            campus = st.text_input(
                "College / Campus Name",
                value=default_campus,
                placeholder="Main Campus",
            )
            mobile_raw = st.text_input(
                "10-Digit Mobile Number",
                value=default_mobile,
                placeholder="e.g., 9876543210",
                max_chars=14,
            )

            c_send, c_quick = st.columns([1.45, 1])
            with c_send:
                send_clicked = st.button("Send OTP", type="primary", use_container_width=True)
            with c_quick:
                if not step2:
                    if st.button("Quick Fill", use_container_width=True, help="Prefill sample student details for fast testing"):
                        st.session_state.auth_prefill_name = "Aarav Deshmukh"
                        st.session_state.auth_prefill_campus = "Main Campus"
                        st.session_state.auth_prefill_mobile = "9876501234"
                        st.rerun()
                else:
                    if st.button("Change Info", use_container_width=True):
                        st.session_state.otp_code = None
                        st.session_state.otp_expires_at = None
                        st.session_state.otp_pending_user = None
                        st.rerun()

            if send_clicked:
                mobile_clean = _normalize_mobile(mobile_raw)
                if not full_name.strip() or len(full_name.strip()) < 2:
                    st.error("Please enter your full name (at least 2 characters).")
                elif not mobile_clean:
                    st.error("Please enter a valid 10-digit mobile number.")
                else:
                    otp = f"{random.randint(0, 999999):06d}"
                    st.session_state.otp_code = otp
                    st.session_state.otp_expires_at = time.time() + OTP_TTL_SECONDS
                    st.session_state.otp_pending_user = {
                        "full_name": full_name.strip(),
                        "campus": campus.strip() or "Main Campus",
                        "mobile": mobile_clean,
                    }
                    _send_sms_otp_hook(mobile_clean, otp)
                    st.rerun()

            if step2:
                remaining = int((st.session_state.otp_expires_at or 0) - time.time())
                if remaining <= 0:
                    st.warning("Your OTP expired (2-minute limit). Click **Send OTP** again.")
                else:
                    mins, secs = divmod(remaining, 60)
                    pct = max(4, min(100, int((remaining / OTP_TTL_SECONDS) * 100)))
                    _html(
                        f"""
                        <div class="cf-otp-banner">
                            <div style="font-size:0.72rem;font-weight:800;text-transform:uppercase;letter-spacing:0.08em;color:var(--cf-match);">
                                Demo OTP · Expires in {mins}:{secs:02d}
                            </div>
                            <div class="cf-otp-code">{_esc(st.session_state.otp_code)}</div>
                            <div style="font-size:0.76rem;color:var(--cf-muted);">
                                Simulated SMS for +91 {_esc(st.session_state.otp_pending_user['mobile'])}
                            </div>
                            <div class="cf-otp-bar-track">
                                <div class="cf-otp-bar-fill" style="width:{pct}%;"></div>
                            </div>
                        </div>
                        """
                    )
                    with st.form("otp_verify_form"):
                        entered_otp = st.text_input(
                            "Enter 6-digit OTP",
                            placeholder="XXXXXX",
                            max_chars=6,
                        )
                        verify_clicked = st.form_submit_button("Verify & Enter CampusFind", use_container_width=True)
                        if verify_clicked:
                            if time.time() > (st.session_state.otp_expires_at or 0):
                                st.error("OTP expired. Click **Send OTP** for a new code.")
                            elif entered_otp.strip() != st.session_state.otp_code:
                                st.error("Incorrect OTP. Please double-check the 6-digit code above.")
                            else:
                                pu = st.session_state.otp_pending_user
                                user = db.get_or_create_user(pu["full_name"], pu["campus"], pu["mobile"])
                                st.session_state.user = user
                                st.session_state.otp_code = None
                                st.session_state.otp_expires_at = None
                                st.session_state.otp_pending_user = None
                                st.rerun()


# ---------------------------------------------------------------------------
# Safe Claim / Contact Dialog
# ---------------------------------------------------------------------------


@st.dialog("Claim / Contact Poster")
def _open_claim_dialog(post: dict[str, Any], current_user: dict[str, Any]) -> None:
    is_found = post["post_type"] == "found"
    badge_cls = "cf-badge-found" if is_found else "cf-badge-lost"
    badge_label = "FOUND" if is_found else "LOST"

    _html(
        f"""
        <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px;">
            <span class="cf-badge {badge_cls}">{badge_label}</span>
            <span class="cf-pill">{_esc(post['category'])}</span>
            <span class="cf-pill">📍 {_esc(post['location'])}</span>
        </div>
        <h4 style="margin:4px 0 4px 0;font-size:1.18rem;">{_esc(post['title'])}</h4>
        <p style="font-size:0.84rem;color:var(--cf-muted);margin:0 0 12px 0;">
            Posted by <strong>{_esc(post['author_name'])}</strong> · {_esc(post['author_campus'])}
        </p>
        """
    )

    if is_found and post.get("verification_question"):
        st.info(f"**Verification Question:** {post['verification_question']}")
        prompt_label = "Your Answer"
        placeholder = "Share the exact detail only the real owner would know..."
    elif is_found:
        st.caption("No verification question was set. Describe identifying details (color, mark, contents) so the finder can confirm.")
        prompt_label = "Proof of Ownership / Message"
        placeholder = "e.g., Small sticker on the back lid and scratch near the hinge..."
    else:
        st.caption("Found this item? Tell the owner where you spotted it and a detail so they can confirm.")
        prompt_label = "Where did you find it?"
        placeholder = "e.g., Picked up near Room 204 desk and keeping it safe..."

    with st.form(f"claim_form_{post['id']}"):
        answer = st.text_area(prompt_label, placeholder=placeholder, height=110)
        submitted = st.form_submit_button("Submit Request", use_container_width=True)
        if submitted:
            if len(answer.strip()) < 3:
                st.error("Please enter a short answer (at least 3 characters).")
            else:
                ok, msg = db.create_claim(post["id"], current_user["id"], answer)
                if ok:
                    st.success(msg)
                    st.info("Track status & WhatsApp contact under **Claims & Posts**.")
                    time.sleep(0.8)
                    st.rerun()
                else:
                    st.error(msg)


# ---------------------------------------------------------------------------
# Dashboard Header, Bento KPI Strip & Card Components
# ---------------------------------------------------------------------------


def _render_hero_and_kpis(kpis: dict[str, int], current_user: dict[str, Any]) -> None:
    first_name = (current_user.get("full_name") or "Student").split()[0]
    total = kpis["active_lost"] + kpis["active_found"] + kpis["reunited"]
    rate = round((kpis["reunited"] / total) * 100) if total > 0 else 0
    ai_label = "Gemini AI Boost Active" if st.session_state.gemini_api_key else "Auto-Match Online"

    _html(
        f"""
        <div class="cf-hero">
            <div>
                <div class="cf-hero-eyebrow"><span class="cf-live-dot"></span> {_esc(current_user['campus'])}</div>
                <div class="cf-hero-title">Hey {_esc(first_name)}, let's <span class="cf-hero-accent">find what matters.</span></div>
                <p class="cf-hero-sub">Post once — CampusFind continuously scans opposite reports and highlights high-confidence matches.</p>
            </div>
            <div class="cf-hero-status">
                <span class="cf-live-dot"></span>
                <span>{ai_label}</span>
            </div>
        </div>
        <div class="cf-kpi-grid">
            <div class="cf-kpi-card">
                <div class="cf-kpi-bar" style="background:linear-gradient(90deg,#FF4D6D,#E11D48);"></div>
                <div class="cf-kpi-row">
                    <div>
                        <div class="cf-kpi-label">Active Lost</div>
                        <div class="cf-kpi-value">{kpis['active_lost']}</div>
                        <div class="cf-kpi-hint">Open reports seeking match</div>
                    </div>
                    <div class="cf-kpi-icon" style="background:var(--cf-lost-soft);color:var(--cf-lost);">⌕</div>
                </div>
            </div>
            <div class="cf-kpi-card">
                <div class="cf-kpi-bar" style="background:linear-gradient(90deg,#10D981,#059669);"></div>
                <div class="cf-kpi-row">
                    <div>
                        <div class="cf-kpi-label">Active Found</div>
                        <div class="cf-kpi-value">{kpis['active_found']}</div>
                        <div class="cf-kpi-hint">Waiting for verified owner</div>
                    </div>
                    <div class="cf-kpi-icon" style="background:var(--cf-found-soft);color:var(--cf-found);">✦</div>
                </div>
            </div>
            <div class="cf-kpi-card">
                <div class="cf-kpi-bar" style="background:linear-gradient(90deg,#2DD4BF,#0D9488);"></div>
                <div class="cf-kpi-row">
                    <div>
                        <div class="cf-kpi-label">Items Reunited</div>
                        <div class="cf-kpi-value">{kpis['reunited']}</div>
                        <div class="cf-kpi-hint">{rate}% recovery rate on campus</div>
                    </div>
                    <div class="cf-kpi-icon" style="background:var(--cf-reunited-soft);color:var(--cf-reunited);">🎉</div>
                </div>
            </div>
        </div>
        """
    )


def _render_match_snippet(m: dict[str, Any]) -> None:
    cand = m["post"]
    is_found = cand["post_type"] == "found"
    badge_cls = "cf-badge-found" if is_found else "cf-badge-lost"
    badge_lbl = "FOUND" if is_found else "LOST"
    ai_tag = " · AI" if m.get("used_gemini") else ""

    chips_html = "".join(f'<span class="cf-reason-chip">{_esc(r)}</span>' for r in m["reasons"])
    if m.get("semantic_note"):
        chips_html = f'<span class="cf-reason-chip">AI: {_esc(m["semantic_note"])}</span>' + chips_html

    _html(
        f"""
        <div class="cf-match-row">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;">
                <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
                    <span class="cf-badge {badge_cls}">{badge_lbl}</span>
                    <span class="cf-badge cf-badge-match">🔥 {m['score']}%{ai_tag}</span>
                </div>
                <span style="font-size:0.74rem;color:var(--cf-muted);">{_format_rel_time(cand['created_at'])}</span>
            </div>
            <div style="font-family:var(--cf-font-display);font-weight:700;font-size:0.95rem;color:var(--cf-text);margin-top:6px;">
                {_esc(cand['title'])}
            </div>
            <div style="font-size:0.78rem;color:var(--cf-muted);">📍 {_esc(cand['location'])} · By {_esc(cand['author_name'])}</div>
            <div class="cf-score-track">
                <div class="cf-score-fill" style="width:{m['score']}%;"></div>
            </div>
            <div class="cf-reason-chips">{chips_html}</div>
        </div>
        """
    )


def _share_summary_text(post: dict[str, Any]) -> str:
    kind = "LOST" if post["post_type"] == "lost" else "FOUND"
    urgent = " [URGENT]" if post.get("is_urgent") else ""
    date_line = f"\nDate: {post['incident_date']}" if post.get("incident_date") else ""
    return (
        f"CampusFind Alert — {kind}{urgent}\n"
        f"Item: {post['title']}\n"
        f"Category: {post['category']}\n"
        f"Location: {post['location']}{date_line}\n"
        f"Details: {post['description']}\n"
        f"Posted by: {post['author_name']} ({post['author_campus']})\n"
        f"Claim or reply safely on CampusFind!"
    )


@st.dialog("Share Item")
def _open_share_dialog(post: dict[str, Any]) -> None:
    text = _share_summary_text(post)
    st.caption("Copy this ready-to-post notice for your college WhatsApp group or class channel.")
    st.code(text, language=None)
    wa_share_url = f"https://wa.me/?text={urllib.parse.quote(text)}"
    st.link_button("Share on WhatsApp", wa_share_url, use_container_width=True)


@st.dialog("Edit Post")
def _open_edit_dialog(post: dict[str, Any], current_user: dict[str, Any]) -> None:
    is_found = post["post_type"] == "found"
    try:
        default_date = (
            datetime.strptime(post["incident_date"], "%Y-%m-%d").date()
            if post.get("incident_date")
            else date.today()
        )
    except ValueError:
        default_date = date.today()

    cat_idx = db.CATEGORIES.index(post["category"]) if post["category"] in db.CATEGORIES else 0
    loc_idx = db.LOCATIONS.index(post["location"]) if post["location"] in db.LOCATIONS else 0

    with st.form(f"edit_post_form_{post['id']}"):
        title = st.text_input("Item Title *", value=post["title"])
        c1, c2 = st.columns(2)
        with c1:
            category = st.selectbox("Category *", db.CATEGORIES, index=cat_idx)
        with c2:
            location = st.selectbox("Campus Location *", db.LOCATIONS, index=loc_idx)

        c3, c4 = st.columns(2)
        with c3:
            incident_dt = st.date_input(
                "Date Lost / Found",
                value=default_date,
                max_value=date.today(),
            )
        with c4:
            is_urgent = st.checkbox(
                "Mark as Urgent",
                value=bool(post.get("is_urgent")),
                help="Highlights critical items like ID Cards, Keys, or Wallets.",
            )

        description = st.text_area("Description *", value=post["description"], height=100)
        verification_q = None
        if is_found:
            verification_q = st.text_input(
                "Verification Question (optional)",
                value=post.get("verification_question") or "",
            )

        new_photo = st.file_uploader(
            "Replace Photo (optional)",
            type=["png", "jpg", "jpeg", "webp"],
        )
        remove_photo = False
        if post.get("image_b64"):
            remove_photo = st.checkbox("Remove current photo", value=False)

        if st.form_submit_button("Save Changes", use_container_width=True):
            if len(title.strip()) < 3:
                st.error("Please enter an item title (at least 3 characters).")
            elif len(description.strip()) < 6:
                st.error("Please enter a brief description (at least 6 characters).")
            else:
                img_b64 = None
                if new_photo is not None:
                    try:
                        img_b64 = db.compress_image_to_base64(new_photo)
                    except Exception as exc:
                        st.error(f"Could not process image: {exc}")
                        return
                ok = db.update_post(
                    post_id=post["id"],
                    owner_id=current_user["id"],
                    title=title,
                    category=category,
                    location=location,
                    description=description,
                    verification_question=verification_q,
                    is_urgent=is_urgent,
                    incident_date=incident_dt.isoformat(),
                    image_b64=img_b64,
                    remove_image=remove_photo,
                )
                if ok:
                    st.toast("Post updated!", icon="✓")
                    st.rerun()
                else:
                    st.error("Could not update this post.")


def _render_post_card(
    post: dict[str, Any],
    matches: list[dict[str, Any]],
    current_user: dict[str, Any],
    saved_ids: set[int],
    key_prefix: str,
) -> None:
    is_found = post["post_type"] == "found"
    is_reunited = post["status"] == "reunited"
    is_owner = post["user_id"] == current_user["id"]
    is_saved = post["id"] in saved_ids

    if post.get("image_b64"):
        media_inner = (
            f'<img class="cf-card-img" src="data:image/jpeg;base64,{post["image_b64"]}" '
            f'alt="{_esc(post["title"])}" loading="lazy" />'
        )
    else:
        icon = CATEGORY_ICONS.get(post["category"], "📦")
        media_inner = f'<div class="cf-card-placeholder">{icon}</div>'

    if is_reunited:
        status_badge = '<span class="cf-badge cf-badge-reunited">✓ Reunited</span>'
    elif is_found:
        status_badge = '<span class="cf-badge cf-badge-found">Found</span>'
    else:
        status_badge = '<span class="cf-badge cf-badge-lost">Lost</span>'

    urgent_badge = (
        '<span class="cf-badge cf-badge-urgent">Urgent</span>'
        if (post.get("is_urgent") and not is_reunited)
        else ""
    )
    match_badge = (
        f'<span class="cf-badge cf-badge-match">🔥 {matches[0]["score"]}%</span>' if matches else ""
    )
    top_right = f'<div style="display:flex;gap:5px;align-items:center;">{urgent_badge}{match_badge}</div>'

    shield_tag = (
        '<span class="cf-pill cf-pill-shield">Verified Claim</span>'
        if (is_found and post.get("verification_question"))
        else ""
    )
    date_tag = (
        f'<span class="cf-pill">🗓 {_esc(post["incident_date"])}</span>'
        if post.get("incident_date")
        else ""
    )
    owner_tag = '<span class="cf-pill">Your Post</span>' if is_owner else ""

    card_html = (
        f'<div class="cf-card">'
        f'<div class="cf-media-wrap">'
        f'{media_inner}'
        f'<div class="cf-media-scrim"></div>'
        f'<div class="cf-media-top">{status_badge}{top_right}</div>'
        f'<div class="cf-media-bottom">'
        f'<span class="cf-glass-chip">📍 {_esc(post["location"])}</span>'
        f'<span class="cf-glass-chip">{_format_rel_time(post["created_at"])}</span>'
        f'</div>'
        f'</div>'
        f'<div class="cf-card-body">'
        f'<div class="cf-card-title">{_esc(post["title"])}</div>'
        f'<div class="cf-card-tags">'
        f'<span class="cf-pill">{CATEGORY_ICONS.get(post["category"], "📦")} {_esc(post["category"])}</span>'
        f'{date_tag}{shield_tag}{owner_tag}'
        f'</div>'
        f'<div class="cf-card-desc">{_esc(post["description"])}</div>'
        f'<div class="cf-card-footer">'
        f'<span class="cf-author-inline"><span class="cf-mini-avatar">{_esc(_initials(post["author_name"]))}</span>{_esc(post["author_name"])}</span>'
        f'<span>{_esc(post["author_campus"])}</span>'
        f'</div>'
        f'</div>'
        f'</div>'
    )
    st.markdown(card_html, unsafe_allow_html=True)

    if matches:
        with st.expander(f"View Potential Matches ({len(matches)})"):
            for m in matches[:4]:
                _render_match_snippet(m)
                cand = m["post"]
                if cand["user_id"] != current_user["id"]:
                    m_label = "Claim This Match" if cand["post_type"] == "found" else "Contact Owner"
                    if st.button(
                        m_label,
                        key=f"{key_prefix}_match_btn_{post['id']}_{cand['id']}",
                        use_container_width=True,
                    ):
                        _open_claim_dialog(cand, current_user)

    if is_owner:
        c1, c2, c3, c4 = st.columns([1.45, 0.85, 0.85, 0.85])
        with c1:
            if not is_reunited and st.button(
                "Reunited",
                key=f"{key_prefix}_reunite_{post['id']}",
                type="primary",
                use_container_width=True,
            ):
                if db.mark_post_reunited(post["id"], current_user["id"]):
                    st.toast("Item marked as Reunited!", icon="🎉")
                    st.rerun()
        with c2:
            if st.button("Edit", key=f"{key_prefix}_edit_{post['id']}", use_container_width=True):
                _open_edit_dialog(post, current_user)
        with c3:
            if st.button("Share", key=f"{key_prefix}_share_{post['id']}", use_container_width=True):
                _open_share_dialog(post)
        with c4:
            if st.button("Delete", key=f"{key_prefix}_del_{post['id']}", use_container_width=True):
                if db.delete_post(post["id"], current_user["id"]):
                    st.toast("Post deleted.")
                    st.rerun()
    elif not is_reunited:
        c1, c2, c3 = st.columns([1.9, 0.95, 0.85])
        with c1:
            btn_label = "Claim / Contact" if is_found else "I Found This"
            if st.button(
                btn_label,
                key=f"{key_prefix}_claim_{post['id']}",
                type="primary",
                use_container_width=True,
            ):
                _open_claim_dialog(post, current_user)
        with c2:
            save_lbl = "★ Saved" if is_saved else "☆ Save"
            if st.button(save_lbl, key=f"{key_prefix}_save_{post['id']}", use_container_width=True):
                now_saved = db.toggle_bookmark(current_user["id"], post["id"])
                st.toast("Saved to bookmarks" if now_saved else "Removed from bookmarks")
                st.rerun()
        with c3:
            if st.button("Share", key=f"{key_prefix}_share_{post['id']}", use_container_width=True):
                _open_share_dialog(post)


# ---------------------------------------------------------------------------
# Tab 1 & 2: Lost Board / Found Board
# ---------------------------------------------------------------------------


def _render_board(
    post_type: str,
    all_open_posts: list[dict[str, Any]],
    current_user: dict[str, Any],
) -> None:
    label = "Lost" if post_type == "lost" else "Found"

    f1, f2, f3, f4 = st.columns([1.85, 0.95, 0.95, 0.95])
    with f1:
        search_q = st.text_input(
            f"Search {label} items",
            key=f"search_{post_type}",
            placeholder="Search item, brand, color, room...",
            label_visibility="collapsed",
        )
    with f2:
        cat_filter = st.selectbox(
            "Category",
            ["All Categories"] + db.CATEGORIES,
            key=f"cat_{post_type}",
            label_visibility="collapsed",
        )
    with f3:
        loc_filter = st.selectbox(
            "Location",
            ["All Locations"] + db.LOCATIONS,
            key=f"loc_{post_type}",
            label_visibility="collapsed",
        )
    with f4:
        sort_by = st.selectbox(
            "Sort",
            ["Newest", "Best Match", "Urgent First", "Oldest", "Title A–Z"],
            key=f"sort_{post_type}",
            label_visibility="collapsed",
        )

    saved_ids = db.get_bookmark_ids(current_user["id"])

    chip_col, count_col = st.columns([2.4, 1])
    with chip_col:
        quick_chip = st.segmented_control(
            "Quick Filter",
            options=["All Items", "High Match", "With Photo", "Saved"],
            default="All Items",
            required=True,
            key=f"chip_{post_type}",
            label_visibility="collapsed",
        )

    filtered = db.get_posts(
        post_type=post_type,
        status="open",
        category=cat_filter,
        location=loc_filter,
        search=search_q,
    )

    # Precompute matches once per card so quick filters and sorting are instant
    enriched: list[tuple[dict[str, Any], list[dict[str, Any]]]] = []
    for p in filtered:
        ms = matcher.find_matches(
            p,
            all_open_posts,
            threshold=matcher.MATCH_THRESHOLD,
            gemini_api_key=st.session_state.gemini_api_key,
            use_gemini=bool(st.session_state.gemini_api_key),
        )
        if quick_chip == "High Match" and not ms:
            continue
        if quick_chip == "With Photo" and not p.get("image_b64"):
            continue
        if quick_chip == "Saved" and p["id"] not in saved_ids:
            continue
        enriched.append((p, ms))

    if sort_by == "Best Match":
        enriched.sort(key=lambda pair: (pair[1][0]["score"] if pair[1] else -1, pair[0]["id"]), reverse=True)
    elif sort_by == "Urgent First":
        enriched.sort(key=lambda pair: (1 if pair[0].get("is_urgent") else 0, pair[0]["id"]), reverse=True)
    elif sort_by == "Oldest":
        enriched.sort(key=lambda pair: (pair[0]["created_at"], pair[0]["id"]))
    elif sort_by == "Title A–Z":
        enriched.sort(key=lambda pair: pair[0]["title"].lower())

    with count_col:
        st.markdown(
            f'<div style="text-align:right;font-size:0.82rem;color:var(--cf-muted);padding-top:8px;">'
            f'Showing <strong style="color:var(--cf-text);">{len(enriched)}</strong> {label.lower()} item(s)</div>',
            unsafe_allow_html=True,
        )

    if not enriched:
        _html(
            f"""
            <div class="cf-empty">
                <div class="cf-empty-icon">{"⌕" if post_type == "lost" else "✦"}</div>
                <div class="cf-empty-title">No {label.lower()} items match this view</div>
                <div class="cf-empty-sub">
                    Adjust your filters, post a new item in <strong>Report an Item</strong>, or click <strong>Load Demo Data</strong> in the sidebar.
                </div>
            </div>
            """
        )
        return

    for i in range(0, len(enriched), 2):
        cols = st.columns(2, gap="medium")
        for col, (post, ms) in zip(cols, enriched[i : i + 2]):
            with col:
                _render_post_card(post, ms, current_user, saved_ids, key_prefix=f"board_{post_type}")


# ---------------------------------------------------------------------------
# Tab 3: Report an Item
# ---------------------------------------------------------------------------


def _render_report_tab(current_user: dict[str, Any]) -> None:
    st.markdown("### Report a Lost or Found Item")
    st.caption("Clear titles and campus spots help Auto-Match score pairs above 60% instantly.")

    last_res = st.session_state.last_submission_result
    if last_res:
        posted = last_res["post"]
        found_matches = last_res["matches"]
        if found_matches:
            _html(
                f"""
                <div class="cf-match-alert">
                    <div class="cf-match-alert-head">
                        <div class="cf-match-alert-title">Possible Match Found!</div>
                        <span class="cf-badge cf-badge-match">🔥 {found_matches[0]['score']}% Top Match</span>
                    </div>
                    <p style="font-size:0.88rem;color:var(--cf-muted);margin:0;">
                        Your {posted['post_type'].upper()} post <strong>"{_esc(posted['title'])}"</strong> matched
                        <strong>{len(found_matches)}</strong> open opposite-type item(s):
                    </p>
                </div>
                """
            )
            for m in found_matches[:3]:
                _render_match_snippet(m)
                cand = m["post"]
                if cand["user_id"] != current_user["id"]:
                    action_lbl = (
                        f"Claim '{cand['title']}'"
                        if cand["post_type"] == "found"
                        else f"Contact Owner of '{cand['title']}'"
                    )
                    if st.button(action_lbl, key=f"instant_match_claim_{cand['id']}", type="primary"):
                        _open_claim_dialog(cand, current_user)
        else:
            st.success(
                f"Posted **{posted['title']}** ({posted['post_type'].upper()})! "
                "No ≥60% matches yet — future opposite posts will auto-match against it."
            )

        if st.button("Dismiss Alert", key="dismiss_last_submission"):
            st.session_state.last_submission_result = None
            st.rerun()
        st.divider()

    v = st.session_state.report_form_version
    post_type_choice = st.segmented_control(
        "Item Status",
        options=["Lost Item", "Found Item"],
        default="Lost Item",
        key=f"report_type_seg_{v}",
    ) or "Lost Item"
    post_type = "found" if "Found" in post_type_choice else "lost"

    with st.container(border=True):
        with st.form(f"report_item_form_{v}", clear_on_submit=False, border=False):
            col1, col2 = st.columns([1.45, 1])
            with col1:
                title = st.text_input(
                    "Item Title *",
                    placeholder="e.g., Black Boat Earbuds / Casio fx-991EX Calculator",
                )
            with col2:
                category = st.selectbox("Category *", db.CATEGORIES)

            loc_col, date_col, urg_col = st.columns([1.4, 1.0, 0.9])
            with loc_col:
                location = st.selectbox("Campus Location *", db.LOCATIONS)
            with date_col:
                incident_dt = st.date_input(
                    f"Date {'Found' if post_type == 'found' else 'Lost'}",
                    value=date.today(),
                    max_value=date.today(),
                )
            with urg_col:
                st.write("")
                st.write("")
                is_urgent = st.checkbox(
                    "Mark Urgent",
                    value=False,
                    help="Highlights essential items (ID Card, Keys, Wallet).",
                )
            description = st.text_area(
                "Description *",
                placeholder="Color, brand, scratches, stickers, room/bench, approximate time...",
                height=110,
            )

            verification_question = None
            if post_type == "found":
                verification_question = st.text_input(
                    "Verification Question (optional — blocks fake claims)",
                    placeholder="e.g., What sticker is on the back? / Last 4 digits of ID?",
                    help="Claimers will see this prompt before contacting you.",
                )

            uploaded_photo = st.file_uploader(
                "Photo Upload (optional — automatically resized & compressed)",
                type=["png", "jpg", "jpeg", "webp"],
            )

            submitted = st.form_submit_button(
                f"Publish {post_type_choice} & Run Auto-Match",
                use_container_width=True,
            )

            if submitted:
                if len(title.strip()) < 3:
                    st.error("Please enter an item title (at least 3 characters).")
                elif len(description.strip()) < 6:
                    st.error("Please enter a brief description (at least 6 characters).")
                else:
                    img_b64 = None
                    if uploaded_photo is not None:
                        try:
                            img_b64 = db.compress_image_to_base64(uploaded_photo)
                        except Exception as exc:
                            st.error(f"Could not process uploaded image: {exc}")
                            return

                    new_post = db.create_post(
                        user_id=current_user["id"],
                        post_type=post_type,
                        title=title.strip(),
                        category=category,
                        location=location,
                        description=description.strip(),
                        image_b64=img_b64,
                        verification_question=verification_question,
                        is_urgent=is_urgent,
                        incident_date=incident_dt.isoformat(),
                    )

                    all_open = db.get_posts(status="open")
                    matches = matcher.find_matches(
                        new_post,
                        all_open,
                        threshold=matcher.MATCH_THRESHOLD,
                        gemini_api_key=st.session_state.gemini_api_key,
                        use_gemini=bool(st.session_state.gemini_api_key),
                    )

                    st.session_state.last_submission_result = {
                        "post": new_post,
                        "matches": matches,
                    }
                    st.session_state.report_form_version += 1
                    if matches:
                        st.toast(f"{len(matches)} Possible Match(es) Found!", icon="🔥")
                    else:
                        st.toast("Item published!", icon="✨")
                    st.rerun()


# ---------------------------------------------------------------------------
# Tab 4: Claims & Posts (Clean Segmented Views)
# ---------------------------------------------------------------------------


def _render_claims_and_posts_tab(current_user: dict[str, Any]) -> None:
    uid = current_user["id"]
    incoming = db.get_incoming_claims(uid)
    outgoing = db.get_outgoing_claims(uid)
    my_posts = db.get_posts(status=None, user_id=uid)

    subview = st.segmented_control(
        "Section",
        options=[
            f"Incoming Claims ({len(incoming)})",
            f"My Requests ({len(outgoing)})",
            f"My Posts ({len(my_posts)})",
        ],
        default=f"Incoming Claims ({len(incoming)})",
        label_visibility="collapsed",
        key="claims_subview",
    ) or f"Incoming Claims ({len(incoming)})"

    if subview.startswith("Incoming"):
        if not incoming:
            _html(
                """
                <div class="cf-empty">
                    <div class="cf-empty-icon">📬</div>
                    <div class="cf-empty-title">No incoming claims yet</div>
                    <div class="cf-empty-sub">When someone responds to your post, their verification answer shows up right here.</div>
                </div>
                """
            )
            return

        for cl in incoming:
            status_map = {
                "pending": ("linear-gradient(135deg,#FFB020,#FF6B35)", "PENDING"),
                "approved": ("linear-gradient(135deg,#10D981,#059669)", "APPROVED"),
                "rejected": ("linear-gradient(135deg,#FF4D6D,#E11D48)", "REJECTED"),
            }
            s_bg, s_label = status_map.get(cl["status"], ("#64748B", cl["status"].upper()))
            reunited_badge = (
                '<span class="cf-badge cf-badge-reunited">✓ Reunited</span>'
                if cl["post_status"] == "reunited"
                else ""
            )
            q_html = (
                f'<div style="font-size:0.80rem;color:var(--cf-muted);margin-top:6px;">'
                f'<strong>Prompt:</strong> {_esc(cl["verification_question"])}</div>'
                if cl.get("verification_question")
                else ""
            )
            _html(
                f"""
                <div class="cf-claim-card">
                    <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;">
                        <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;">
                            <span class="cf-badge" style="background:{s_bg};">{s_label}</span>
                            {reunited_badge}
                            <span class="cf-pill">📍 {_esc(cl['post_location'])}</span>
                        </div>
                        <span style="font-size:0.75rem;color:var(--cf-muted);">{_format_rel_time(cl['created_at'])}</span>
                    </div>
                    <div style="font-family:var(--cf-font-display);font-weight:700;font-size:1.02rem;margin-top:9px;color:var(--cf-text);">
                        {_esc(cl['post_title'])}
                    </div>
                    <div style="font-size:0.83rem;color:var(--cf-muted);">
                        From <strong>{_esc(cl['claimer_name'])}</strong> · {_esc(cl['claimer_campus'])}
                    </div>
                    {q_html}
                    <div class="cf-answer-box"><strong>Answer:</strong> {_esc(cl['answer'])}</div>
                </div>
                """
            )
            if cl["status"] == "pending":
                b1, b2, _ = st.columns([1, 1, 2])
                with b1:
                    if st.button("Approve", key=f"approve_claim_{cl['id']}", type="primary", use_container_width=True):
                        if db.update_claim_status(cl["id"], uid, "approved"):
                            st.toast("Approved! WhatsApp contact unlocked.", icon="✅")
                            st.rerun()
                with b2:
                    if st.button("Reject", key=f"reject_claim_{cl['id']}", use_container_width=True):
                        if db.update_claim_status(cl["id"], uid, "rejected"):
                            st.toast("Claim rejected.")
                            st.rerun()
            elif cl["status"] == "approved":
                wa_url = _whatsapp_link(
                    cl["claimer_mobile"], cl["post_title"], cl["claimer_name"], cl["post_type"]
                )
                w1, w2, _ = st.columns([1.4, 1.4, 1.2])
                with w1:
                    st.link_button("WhatsApp Claimer", wa_url, use_container_width=True)
                with w2:
                    if cl["post_status"] != "reunited":
                        if st.button(
                            "Mark as Reunited",
                            key=f"reunite_from_claim_{cl['id']}",
                            type="primary",
                            use_container_width=True,
                        ):
                            if db.mark_post_reunited(cl["post_id"], uid):
                                st.balloons()
                                st.toast("Marked as Reunited!", icon="🎉")
                                st.rerun()
                    else:
                        st.caption("✓ Handover complete")

    elif subview.startswith("My Requests"):
        if not outgoing:
            _html(
                """
                <div class="cf-empty">
                    <div class="cf-empty-icon">💬</div>
                    <div class="cf-empty-title">No outgoing requests yet</div>
                    <div class="cf-empty-sub">When you claim a Found item or respond to a Lost post, track approval status here.</div>
                </div>
                """
            )
            return

        for cl in outgoing:
            status_map = {
                "pending": ("linear-gradient(135deg,#FFB020,#FF6B35)", "PENDING REVIEW"),
                "approved": ("linear-gradient(135deg,#10D981,#059669)", "APPROVED"),
                "rejected": ("linear-gradient(135deg,#FF4D6D,#E11D48)", "REJECTED"),
            }
            s_bg, s_label = status_map.get(cl["status"], ("#64748B", cl["status"].upper()))
            _html(
                f"""
                <div class="cf-claim-card">
                    <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;">
                        <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;">
                            <span class="cf-badge" style="background:{s_bg};">{s_label}</span>
                            <span class="cf-pill">{_esc(cl['post_category'])}</span>
                            <span class="cf-pill">📍 {_esc(cl['post_location'])}</span>
                        </div>
                        <span style="font-size:0.75rem;color:var(--cf-muted);">{_format_rel_time(cl['created_at'])}</span>
                    </div>
                    <div style="font-family:var(--cf-font-display);font-weight:700;font-size:1.02rem;margin-top:9px;color:var(--cf-text);">
                        {_esc(cl['post_title'])}
                    </div>
                    <div style="font-size:0.83rem;color:var(--cf-muted);">
                        Posted by <strong>{_esc(cl['owner_name'])}</strong> · {_esc(cl['owner_campus'])}
                    </div>
                    <div class="cf-answer-box"><strong>Your message:</strong> {_esc(cl['answer'])}</div>
                </div>
                """
            )
            if cl["status"] == "approved":
                wa_url = _whatsapp_link(
                    cl["owner_mobile"], cl["post_title"], cl["owner_name"], cl["post_type"]
                )
                st.link_button(f"WhatsApp {cl['owner_name']}", wa_url)

    else:
        if not my_posts:
            _html(
                """
                <div class="cf-empty">
                    <div class="cf-empty-icon">✦</div>
                    <div class="cf-empty-title">No posts yet</div>
                    <div class="cf-empty-sub">Head over to <strong>Report an Item</strong> to create your first listing.</div>
                </div>
                """
            )
            return

        for post in my_posts:
            is_found = post["post_type"] == "found"
            is_reunited = post["status"] == "reunited"
            b_cls = (
                "cf-badge-reunited"
                if is_reunited
                else ("cf-badge-found" if is_found else "cf-badge-lost")
            )
            b_lbl = "REUNITED" if is_reunited else ("FOUND" if is_found else "LOST")

            c_info, c_act1, c_act2, c_act3 = st.columns([2.85, 0.95, 0.72, 0.78])
            with c_info:
                _html(
                    f"""
                    <div class="cf-mypost-row">
                        <div>
                            <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
                                <span class="cf-badge {b_cls}">{b_lbl}</span>
                                <strong style="font-family:var(--cf-font-display);font-size:0.96rem;color:var(--cf-text);">{_esc(post['title'])}</strong>
                            </div>
                            <div style="font-size:0.78rem;color:var(--cf-muted);margin-top:4px;">
                                {_esc(post['category'])} · 📍 {_esc(post['location'])} · {_format_rel_time(post['created_at'])}
                            </div>
                        </div>
                    </div>
                    """
                )
            with c_act1:
                if not is_reunited:
                    if st.button("Reunited", key=f"mypost_reunite_{post['id']}", use_container_width=True):
                        if db.mark_post_reunited(post["id"], uid):
                            st.toast("Marked as Reunited!", icon="🎉")
                            st.rerun()
                else:
                    st.caption("✓ Closed")
            with c_act2:
                if st.button("Edit", key=f"mypost_edit_{post['id']}", use_container_width=True):
                    _open_edit_dialog(post, current_user)
            with c_act3:
                if st.button("Delete", key=f"mypost_del_{post['id']}", use_container_width=True):
                    if db.delete_post(post["id"], uid):
                        st.toast("Post deleted.")
                        st.rerun()


# ---------------------------------------------------------------------------
# Main App
# ---------------------------------------------------------------------------


def main() -> None:
    _init_session_state()

    # Render sidebar (theme callbacks run before rerun so CSS updates immediately)
    _render_sidebar()

    # Inject Deep Pine & Sage / Warm Linen & Teal CSS
    st.markdown(theme.generate_css(st.session_state.dark_mode), unsafe_allow_html=True)

    # Always-visible top-right Light / Dark toggle bar
    _render_top_theme_bar()

    # Auth Gate
    if not st.session_state.user:
        _render_auth_gate()
        return

    current_user = st.session_state.user
    kpis = db.get_kpi_counts()
    _render_hero_and_kpis(kpis, current_user)

    reunited_recent = db.get_posts(status="reunited")[:3]
    if reunited_recent:
        names = " · ".join(_esc(p["title"]) for p in reunited_recent)
        _html(
            f"""
            <div class="cf-reunited-strip">
                <div><strong>🎉 Recent Reunions:</strong> {names}</div>
                <span class="cf-badge cf-badge-reunited">{kpis['reunited']} Returned</span>
            </div>
            """
        )

    all_open_posts = db.get_posts(status="open")
    pending_claims = db.count_pending_incoming_claims(current_user["id"])
    nav_labels = {
        "lost": f"Lost Board · {kpis['active_lost']}",
        "found": f"Found Board · {kpis['active_found']}",
        "report": "Report an Item",
        "claims": f"Claims & Posts ({pending_claims})" if pending_claims > 0 else "Claims & Posts",
    }

    selected_nav = st.segmented_control(
        "Navigation",
        options=["lost", "found", "report", "claims"],
        format_func=lambda k: nav_labels[k],
        default=st.session_state.last_nav_section,
        required=True,
        key="main_nav_toggle",
        label_visibility="collapsed",
        width="stretch",
    )
    st.session_state.last_nav_section = selected_nav

    if selected_nav == "lost":
        _render_board("lost", all_open_posts, current_user)
    elif selected_nav == "found":
        _render_board("found", all_open_posts, current_user)
    elif selected_nav == "report":
        _render_report_tab(current_user)
    else:
        _render_claims_and_posts_tab(current_user)


if __name__ == "__main__":
    main()
