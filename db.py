"""SQLite database layer and image helpers for CampusFind."""

from __future__ import annotations

import base64
import io
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from PIL import Image, ImageDraw, ImageFont, ImageOps

DB_PATH = Path(__file__).resolve().parent / "campusfind.db"

CATEGORIES = [
    "ID Card",
    "Electronics",
    "Keys",
    "Notebook/Books",
    "Bottle/Bag",
    "Wallet",
    "Other",
]

LOCATIONS = [
    "Central Library",
    "Canteen",
    "Main Building",
    "Hostel",
    "Sports Ground",
    "Parking",
    "Lab Block",
]


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


@contextmanager
def get_conn(db_path: Path | str | None = None) -> Iterator[sqlite3.Connection]:
    path = str(db_path or DB_PATH)
    conn = sqlite3.connect(path, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path | str | None = None) -> None:
    """Create database tables and indexes if they do not already exist."""
    with get_conn(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                campus TEXT NOT NULL DEFAULT 'Main Campus',
                mobile TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                post_type TEXT NOT NULL CHECK (post_type IN ('lost', 'found')),
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                location TEXT NOT NULL,
                description TEXT NOT NULL,
                image_b64 TEXT,
                verification_question TEXT,
                status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'reunited')),
                is_demo INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                reunited_at TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS claims (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id INTEGER NOT NULL,
                claimer_id INTEGER NOT NULL,
                answer TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected')),
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE,
                FOREIGN KEY (claimer_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS bookmarks (
                user_id INTEGER NOT NULL,
                post_id INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                PRIMARY KEY (user_id, post_id),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_posts_type_status ON posts(post_type, status);
            CREATE INDEX IF NOT EXISTS idx_posts_user ON posts(user_id);
            CREATE INDEX IF NOT EXISTS idx_claims_post ON claims(post_id);
            CREATE INDEX IF NOT EXISTS idx_claims_claimer ON claims(claimer_id);
            CREATE INDEX IF NOT EXISTS idx_bookmarks_user ON bookmarks(user_id);
            """
        )
        # Safe additive migrations for existing databases
        cols = {row["name"] for row in conn.execute("PRAGMA table_info(posts)").fetchall()}
        if "is_urgent" not in cols:
            conn.execute("ALTER TABLE posts ADD COLUMN is_urgent INTEGER NOT NULL DEFAULT 0")
        if "incident_date" not in cols:
            conn.execute("ALTER TABLE posts ADD COLUMN incident_date TEXT")
        if "updated_at" not in cols:
            conn.execute("ALTER TABLE posts ADD COLUMN updated_at TEXT")


# ---------------------------------------------------------------------------
# Image Helpers
# ---------------------------------------------------------------------------


def compress_image_to_base64(
    source: Any,
    max_size: tuple[int, int] = (720, 720),
    quality: int = 75,
) -> str:
    """Resize and compress an uploaded image file/bytes into a base64 JPEG string."""
    img = Image.open(source)
    img = ImageOps.exif_transpose(img)
    if img.mode in ("RGBA", "LA", "P"):
        background = Image.new("RGB", img.size, (241, 245, 249))
        converted = img.convert("RGBA")
        background.paste(converted, mask=converted.split()[-1])
        img = background
    elif img.mode != "RGB":
        img = img.convert("RGB")

    img.thumbnail(max_size, Image.Resampling.LANCZOS)
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=quality, optimize=True)
    return base64.b64encode(buffer.getvalue()).decode("ascii")


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNS.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def generate_demo_image_b64(
    label: str,
    tag: str,
    bg_hex: str,
    accent_hex: str,
    badge_text: str,
    icon_glyph: str = "",
) -> str:
    """Generate a modern editorial gradient card thumbnail for demo items."""
    w, h = 640, 400
    c1 = _hex_to_rgb(bg_hex)
    c2 = _hex_to_rgb(accent_hex)

    # Smooth diagonal gradient base
    img = Image.new("RGB", (w, h), c1)
    draw = ImageDraw.Draw(img, "RGBA")
    for y in range(0, h, 2):
        t = y / max(1, h - 1)
        r = int(c1[0] * (1 - 0.55 * t) + c2[0] * (0.55 * t))
        g = int(c1[1] * (1 - 0.55 * t) + c2[1] * (0.55 * t))
        b = int(c1[2] * (1 - 0.55 * t) + c2[2] * (0.55 * t))
        draw.rectangle([0, y, w, y + 2], fill=(r, g, b, 255))

    # Soft translucent geometric bokeh orbs for depth
    draw.ellipse([w - 230, -110, w + 90, 210], fill=(255, 255, 255, 30))
    draw.ellipse([w - 170, -50, w + 30, 150], fill=(c2[0], c2[1], c2[2], 70))
    draw.ellipse([-120, h - 200, 180, h + 100], fill=(255, 255, 255, 22))
    draw.ellipse([40, 40, 148, 148], outline=(255, 255, 255, 38), width=2)

    # Crisp diagonal subtle grid accent lines
    for offset in range(-h, w + h, 72):
        draw.line([(offset, 0), (offset + 140, h)], fill=(255, 255, 255, 11), width=1)

    font_tag = _load_font(20)
    font_title = _load_font(38)
    font_sub = _load_font(21)

    # Short centered monospace-style category pill badge
    short_code = (icon_glyph or tag.split("·")[0].strip()[:12]).upper()
    draw.rounded_rectangle([w // 2 - 96, 98, w // 2 + 96, 136], radius=19, fill=(255, 255, 255, 34))
    draw.rounded_rectangle([w // 2 - 96, 98, w // 2 + 96, 136], radius=19, outline=(255, 255, 255, 78), width=1)
    draw.text((w // 2, 117), short_code, fill=(255, 255, 255, 240), font=font_tag, anchor="mm")

    # Clean wrapped headline right on the rich gradient
    words = label.split()
    lines: list[str] = []
    cur = ""
    for word in words:
        test = f"{cur} {word}".strip()
        if len(test) <= 19:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    lines = lines[:2]

    start_y = 186 if len(lines) == 2 else 210
    for idx, line in enumerate(lines):
        # Soft drop shadow for legibility
        draw.text((w // 2, start_y + idx * 48 + 2), line, fill=(9, 9, 15, 120), font=font_title, anchor="mm")
        draw.text((w // 2, start_y + idx * 48), line, fill=(255, 255, 255, 252), font=font_title, anchor="mm")

    sub_y = start_y + len(lines) * 48 + 16
    draw.text((w // 2, sub_y), tag, fill=(241, 245, 249, 205), font=font_sub, anchor="mm")

    buffer = io.BytesIO()
    img.convert("RGB").save(buffer, format="JPEG", quality=86, optimize=True)
    return base64.b64encode(buffer.getvalue()).decode("ascii")


# ---------------------------------------------------------------------------
# Users CRUD
# ---------------------------------------------------------------------------


def get_or_create_user(
    full_name: str,
    campus: str,
    mobile: str,
    db_path: Path | str | None = None,
) -> dict[str, Any]:
    """Fetch user by mobile or insert new one; update name/campus if changed."""
    clean_name = full_name.strip()
    clean_campus = campus.strip() or "Main Campus"
    clean_mobile = mobile.strip()

    with get_conn(db_path) as conn:
        row = conn.execute("SELECT * FROM users WHERE mobile = ?", (clean_mobile,)).fetchone()
        if row:
            if row["full_name"] != clean_name or row["campus"] != clean_campus:
                conn.execute(
                    "UPDATE users SET full_name = ?, campus = ? WHERE id = ?",
                    (clean_name, clean_campus, row["id"]),
                )
                row = conn.execute("SELECT * FROM users WHERE id = ?", (row["id"],)).fetchone()
            return dict(row)

        cur = conn.execute(
            "INSERT INTO users (full_name, campus, mobile, created_at) VALUES (?, ?, ?, ?)",
            (clean_name, clean_campus, clean_mobile, _utc_now()),
        )
        new_row = conn.execute("SELECT * FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
        return dict(new_row)


def get_user_by_id(user_id: int, db_path: Path | str | None = None) -> dict[str, Any] | None:
    with get_conn(db_path) as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return dict(row) if row else None


# ---------------------------------------------------------------------------
# Posts CRUD
# ---------------------------------------------------------------------------


def create_post(
    user_id: int,
    post_type: str,
    title: str,
    category: str,
    location: str,
    description: str,
    image_b64: str | None = None,
    verification_question: str | None = None,
    is_urgent: bool = False,
    incident_date: str | None = None,
    is_demo: bool = False,
    db_path: Path | str | None = None,
) -> dict[str, Any]:
    now = _utc_now()
    with get_conn(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO posts (
                user_id, post_type, title, category, location, description,
                image_b64, verification_question, is_urgent, incident_date,
                status, is_demo, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'open', ?, ?, ?)
            """,
            (
                user_id,
                post_type.lower().strip(),
                title.strip(),
                category.strip(),
                location.strip(),
                description.strip(),
                image_b64,
                (verification_question or "").strip() or None,
                1 if is_urgent else 0,
                (incident_date or "").strip() or None,
                1 if is_demo else 0,
                now,
                now,
            ),
        )
        row = conn.execute(
            """
            SELECT p.*, u.full_name AS author_name, u.campus AS author_campus, u.mobile AS author_mobile
            FROM posts p
            JOIN users u ON u.id = p.user_id
            WHERE p.id = ?
            """,
            (cur.lastrowid,),
        ).fetchone()
        return dict(row)


def update_post(
    post_id: int,
    owner_id: int,
    title: str,
    category: str,
    location: str,
    description: str,
    verification_question: str | None = None,
    is_urgent: bool = False,
    incident_date: str | None = None,
    image_b64: str | None = None,
    remove_image: bool = False,
    db_path: Path | str | None = None,
) -> bool:
    """Update an existing post owned by owner_id."""
    with get_conn(db_path) as conn:
        existing = conn.execute(
            "SELECT id, image_b64 FROM posts WHERE id = ? AND user_id = ?",
            (post_id, owner_id),
        ).fetchone()
        if not existing:
            return False

        final_img = None if remove_image else (image_b64 if image_b64 is not None else existing["image_b64"])
        cur = conn.execute(
            """
            UPDATE posts
            SET title = ?, category = ?, location = ?, description = ?,
                verification_question = ?, is_urgent = ?, incident_date = ?,
                image_b64 = ?, updated_at = ?
            WHERE id = ? AND user_id = ?
            """,
            (
                title.strip(),
                category.strip(),
                location.strip(),
                description.strip(),
                (verification_question or "").strip() or None,
                1 if is_urgent else 0,
                (incident_date or "").strip() or None,
                final_img,
                _utc_now(),
                post_id,
                owner_id,
            ),
        )
        return cur.rowcount > 0


# ---------------------------------------------------------------------------
# Bookmarks CRUD
# ---------------------------------------------------------------------------


def get_bookmark_ids(user_id: int, db_path: Path | str | None = None) -> set[int]:
    with get_conn(db_path) as conn:
        rows = conn.execute("SELECT post_id FROM bookmarks WHERE user_id = ?", (user_id,)).fetchall()
        return {int(r["post_id"]) for r in rows}


def toggle_bookmark(user_id: int, post_id: int, db_path: Path | str | None = None) -> bool:
    """Toggle bookmark for (user_id, post_id). Returns True if now saved, False if removed."""
    with get_conn(db_path) as conn:
        existing = conn.execute(
            "SELECT 1 FROM bookmarks WHERE user_id = ? AND post_id = ?",
            (user_id, post_id),
        ).fetchone()
        if existing:
            conn.execute("DELETE FROM bookmarks WHERE user_id = ? AND post_id = ?", (user_id, post_id))
            return False
        conn.execute(
            "INSERT INTO bookmarks (user_id, post_id, created_at) VALUES (?, ?, ?)",
            (user_id, post_id, _utc_now()),
        )
        return True


def get_posts(
    post_type: str | None = None,
    status: str | None = "open",
    category: str | None = None,
    location: str | None = None,
    search: str | None = None,
    user_id: int | None = None,
    db_path: Path | str | None = None,
) -> list[dict[str, Any]]:
    query = """
        SELECT p.*, u.full_name AS author_name, u.campus AS author_campus, u.mobile AS author_mobile
        FROM posts p
        JOIN users u ON u.id = p.user_id
        WHERE 1=1
    """
    params: list[Any] = []

    if post_type:
        query += " AND p.post_type = ?"
        params.append(post_type.lower())
    if status:
        query += " AND p.status = ?"
        params.append(status.lower())
    if category and category != "All Categories":
        query += " AND p.category = ?"
        params.append(category)
    if location and location != "All Locations":
        query += " AND p.location = ?"
        params.append(location)
    if user_id is not None:
        query += " AND p.user_id = ?"
        params.append(user_id)
    if search and search.strip():
        like = f"%{search.strip()}%"
        query += " AND (p.title LIKE ? OR p.description LIKE ? OR p.category LIKE ? OR p.location LIKE ?)"
        params.extend([like, like, like, like])

    query += " ORDER BY p.created_at DESC, p.id DESC"

    with get_conn(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


def get_post_by_id(post_id: int, db_path: Path | str | None = None) -> dict[str, Any] | None:
    with get_conn(db_path) as conn:
        row = conn.execute(
            """
            SELECT p.*, u.full_name AS author_name, u.campus AS author_campus, u.mobile AS author_mobile
            FROM posts p
            JOIN users u ON u.id = p.user_id
            WHERE p.id = ?
            """,
            (post_id,),
        ).fetchone()
        return dict(row) if row else None


def get_kpi_counts(db_path: Path | str | None = None) -> dict[str, int]:
    with get_conn(db_path) as conn:
        lost_open = conn.execute(
            "SELECT COUNT(*) FROM posts WHERE post_type = 'lost' AND status = 'open'"
        ).fetchone()[0]
        found_open = conn.execute(
            "SELECT COUNT(*) FROM posts WHERE post_type = 'found' AND status = 'open'"
        ).fetchone()[0]
        reunited = conn.execute(
            "SELECT COUNT(*) FROM posts WHERE status = 'reunited'"
        ).fetchone()[0]
        return {
            "active_lost": int(lost_open),
            "active_found": int(found_open),
            "reunited": int(reunited),
        }


def mark_post_reunited(
    post_id: int,
    owner_id: int,
    db_path: Path | str | None = None,
) -> bool:
    with get_conn(db_path) as conn:
        cur = conn.execute(
            """
            UPDATE posts
            SET status = 'reunited', reunited_at = ?
            WHERE id = ? AND user_id = ?
            """,
            (_utc_now(), post_id, owner_id),
        )
        return cur.rowcount > 0


def delete_post(
    post_id: int,
    owner_id: int,
    db_path: Path | str | None = None,
) -> bool:
    with get_conn(db_path) as conn:
        cur = conn.execute(
            "DELETE FROM posts WHERE id = ? AND user_id = ?",
            (post_id, owner_id),
        )
        return cur.rowcount > 0


# ---------------------------------------------------------------------------
# Claims CRUD
# ---------------------------------------------------------------------------


def create_claim(
    post_id: int,
    claimer_id: int,
    answer: str,
    db_path: Path | str | None = None,
) -> tuple[bool, str]:
    with get_conn(db_path) as conn:
        post = conn.execute(
            "SELECT id, user_id, status FROM posts WHERE id = ?",
            (post_id,),
        ).fetchone()
        if not post:
            return False, "This item no longer exists."
        if post["status"] != "open":
            return False, "This item has already been marked as reunited."
        if post["user_id"] == claimer_id:
            return False, "You cannot submit a claim on your own post."

        existing = conn.execute(
            """
            SELECT id, status FROM claims
            WHERE post_id = ? AND claimer_id = ? AND status IN ('pending', 'approved')
            """,
            (post_id, claimer_id),
        ).fetchone()
        if existing:
            return False, f"You already have an {existing['status']} claim for this item."

        now = _utc_now()
        conn.execute(
            """
            INSERT INTO claims (post_id, claimer_id, answer, status, created_at, updated_at)
            VALUES (?, ?, ?, 'pending', ?, ?)
            """,
            (post_id, claimer_id, answer.strip(), now, now),
        )
        return True, "Claim submitted! The poster will review your verification answer."


def get_incoming_claims(owner_id: int, db_path: Path | str | None = None) -> list[dict[str, Any]]:
    with get_conn(db_path) as conn:
        rows = conn.execute(
            """
            SELECT
                c.*,
                p.title AS post_title,
                p.post_type AS post_type,
                p.category AS post_category,
                p.location AS post_location,
                p.status AS post_status,
                p.verification_question AS verification_question,
                u.full_name AS claimer_name,
                u.campus AS claimer_campus,
                u.mobile AS claimer_mobile
            FROM claims c
            JOIN posts p ON p.id = c.post_id
            JOIN users u ON u.id = c.claimer_id
            WHERE p.user_id = ?
            ORDER BY
                CASE c.status WHEN 'pending' THEN 0 WHEN 'approved' THEN 1 ELSE 2 END,
                c.created_at DESC
            """,
            (owner_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def get_outgoing_claims(claimer_id: int, db_path: Path | str | None = None) -> list[dict[str, Any]]:
    with get_conn(db_path) as conn:
        rows = conn.execute(
            """
            SELECT
                c.*,
                p.title AS post_title,
                p.post_type AS post_type,
                p.category AS post_category,
                p.location AS post_location,
                p.status AS post_status,
                p.verification_question AS verification_question,
                u.full_name AS owner_name,
                u.campus AS owner_campus,
                u.mobile AS owner_mobile
            FROM claims c
            JOIN posts p ON p.id = c.post_id
            JOIN users u ON u.id = p.user_id
            WHERE c.claimer_id = ?
            ORDER BY c.created_at DESC
            """,
            (claimer_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def update_claim_status(
    claim_id: int,
    owner_id: int,
    new_status: str,
    db_path: Path | str | None = None,
) -> bool:
    if new_status not in ("approved", "rejected"):
        return False
    with get_conn(db_path) as conn:
        cur = conn.execute(
            """
            UPDATE claims
            SET status = ?, updated_at = ?
            WHERE id = ?
              AND post_id IN (SELECT id FROM posts WHERE user_id = ?)
            """,
            (new_status, _utc_now(), claim_id, owner_id),
        )
        return cur.rowcount > 0


def count_pending_incoming_claims(owner_id: int, db_path: Path | str | None = None) -> int:
    with get_conn(db_path) as conn:
        return int(
            conn.execute(
                """
                SELECT COUNT(*)
                FROM claims c
                JOIN posts p ON p.id = c.post_id
                WHERE p.user_id = ? AND c.status = 'pending' AND p.status = 'open'
                """,
                (owner_id,),
            ).fetchone()[0]
        )


# ---------------------------------------------------------------------------
# Demo Data Seeder
# ---------------------------------------------------------------------------


_DEMO_ART_MAP: dict[str, tuple[str, str, str, str, str]] = {
    "Black Boat Earbuds": ("Black Boat Earbuds", "Electronics · Central Library", "#1E1438", "#7C5CFF", "AUDIO"),
    "Black Boat Earbuds Case": ("Boat Earbuds Case", "Electronics · Central Library", "#06362F", "#10D981", "AUDIO"),
    "Casio fx-991EX Calculator": ("Casio fx-991EX", "Electronics · Lab Block", "#2D163A", "#EC4899", "CALC"),
    "Casio Scientific Calculator fx-991EX": ("Casio Calculator", "Electronics · Lab Block", "#0B3A3D", "#2DD4BF", "CALC"),
    "Blue Milton Water Bottle": ("Milton Water Bottle", "Bottle/Bag · Sports Ground", "#10244D", "#3B82F6", "BOTTLE"),
    "Blue Milton Thermosteel Bottle": ("Blue Milton Bottle", "Bottle/Bag · Sports Ground", "#083A3A", "#14B8A6", "BOTTLE"),
    "College ID Card - CSE Dept": ("College ID Card", "ID Card · Canteen", "#0A332A", "#22C55E", "ID CARD"),
    "Bike Keys with Red Keychain": ("Bike & Hostel Keys", "Keys · Parking", "#3F1223", "#FF4D6D", "KEYS"),
    "Classmate Spiral Notebook - DBMS": ("DBMS Notebook", "Books · Main Building", "#152E3E", "#06B6D4", "NOTES"),
    "Brown Leather Wallet": ("Leather Wallet", "Wallet · Hostel", "#3B1D0E", "#F59E0B", "WALLET"),
}


def refresh_demo_images(db_path: Path | str | None = None) -> int:
    """Refresh artwork for existing demo posts without touching user posts or claims."""
    updated = 0
    with get_conn(db_path) as conn:
        rows = conn.execute("SELECT id, title, post_type FROM posts WHERE is_demo = 1").fetchall()
        for row in rows:
            art = _DEMO_ART_MAP.get(row["title"])
            if not art:
                continue
            label, tag, bg_hex, accent_hex, short_code = art
            img_b64 = generate_demo_image_b64(label, tag, bg_hex, accent_hex, row["post_type"], short_code)
            conn.execute("UPDATE posts SET image_b64 = ? WHERE id = ?", (img_b64, row["id"]))
            updated += 1
    return updated


def load_demo_data(db_path: Path | str | None = None) -> tuple[int, str]:
    """Populate realistic Indian campus demo posts with deliberate Lost↔Found match pairs."""
    with get_conn(db_path) as conn:
        existing_demo = conn.execute("SELECT COUNT(*) FROM posts WHERE is_demo = 1").fetchone()[0]
    if existing_demo > 0:
        refresh_demo_images(db_path=db_path)
        return 0, "Demo data is already loaded on the board."

    demo_users = [
        ("Aarav Sharma", "Main Campus", "9876543210"),
        ("Priya Patel", "Main Campus", "9820112233"),
        ("Rohan Verma", "North Block Campus", "9911223344"),
        ("Ananya Iyer", "Main Campus", "9845056789"),
        ("Kabir Mehta", "Engineering Wing", "9765432109"),
    ]
    user_ids = [get_or_create_user(n, c, m, db_path=db_path)["id"] for n, c, m in demo_users]

    demo_posts = [
        # Pair 1: Boat Earbuds in Central Library (High rule-based match ~88%+)
        {
            "user_id": user_ids[0],
            "post_type": "lost",
            "title": "Black Boat Earbuds",
            "category": "Electronics",
            "location": "Central Library",
            "description": "Lost my black boAt Airdopes earbuds charging case near the 2nd floor reading desk. Small scratch on lid.",
            "verification_question": None,
        },
        {
            "user_id": user_ids[1],
            "post_type": "found",
            "title": "Black Boat Earbuds Case",
            "category": "Electronics",
            "location": "Central Library",
            "description": "Found a black boAt wireless earbuds charging case on the 2nd floor study desk inside Central Library.",
            "verification_question": "What exact boAt model number or sticker/mark is on the charging case?",
        },
        # Pair 2: Casio Calculator in Lab Block (High rule-based match ~93%+)
        {
            "user_id": user_ids[2],
            "post_type": "lost",
            "title": "Casio fx-991EX Calculator",
            "category": "Electronics",
            "location": "Lab Block",
            "description": "Left my black Casio fx-991EX ClassWiz scientific calculator after the DSP lab session in Room 304.",
            "verification_question": None,
        },
        {
            "user_id": user_ids[3],
            "post_type": "found",
            "title": "Casio Scientific Calculator fx-991EX",
            "category": "Electronics",
            "location": "Lab Block",
            "description": "Found a Casio fx-991EX ClassWiz scientific calculator on the back bench of Lab Block Room 304.",
            "verification_question": "What initials or sticker are written inside the slide cover?",
        },
        # Pair 3: Blue Milton Water Bottle in Sports Ground (High rule-based match ~89%+)
        {
            "user_id": user_ids[4],
            "post_type": "lost",
            "title": "Blue Milton Water Bottle",
            "category": "Bottle/Bag",
            "location": "Sports Ground",
            "description": "Misplaced my 1L blue Milton Thermosteel water bottle near the badminton bleachers during evening practice.",
            "verification_question": None,
        },
        {
            "user_id": user_ids[0],
            "post_type": "found",
            "title": "Blue Milton Thermosteel Bottle",
            "category": "Bottle/Bag",
            "location": "Sports Ground",
            "description": "Picked up a blue Milton steel water bottle left by the bleachers at Sports Ground after evening match.",
            "verification_question": "What colour is the cap strap or is there a dent on the base?",
        },
        # Extra realistic Indian campus items (ID Card, Keys, Notebook, Wallet)
        {
            "user_id": user_ids[1],
            "post_type": "found",
            "title": "College ID Card - CSE Dept",
            "category": "ID Card",
            "location": "Canteen",
            "description": "Found a laminated student ID card with blue lanyard near the Canteen chai counter around 1:30 PM.",
            "verification_question": "What are the last 4 digits of the roll number / ID number?",
        },
        {
            "user_id": user_ids[3],
            "post_type": "lost",
            "title": "Bike Keys with Red Keychain",
            "category": "Keys",
            "location": "Parking",
            "description": "Dropped my Activa and hostel room keys together with a small red Royal Enfield cloth keychain near Gate 2 parking.",
            "verification_question": None,
        },
        {
            "user_id": user_ids[2],
            "post_type": "found",
            "title": "Classmate Spiral Notebook - DBMS",
            "category": "Notebook/Books",
            "location": "Main Building",
            "description": "Found a thick Classmate spiral notebook containing handwritten DBMS SQL notes and exam diagrams in Hall B.",
            "verification_question": "What name or roll number is written on the top right corner of page 1?",
        },
        {
            "user_id": user_ids[4],
            "post_type": "lost",
            "title": "Brown Leather Wallet",
            "category": "Wallet",
            "location": "Hostel",
            "description": "Lost a compact brown bi-fold leather wallet containing Metro card and library pass near Hostel Block A mess.",
            "verification_question": None,
        },
    ]

    for item in demo_posts:
        art = _DEMO_ART_MAP[item["title"]]
        img_b64 = generate_demo_image_b64(art[0], art[1], art[2], art[3], item["post_type"], art[4])
        create_post(
            user_id=item["user_id"],
            post_type=item["post_type"],
            title=item["title"],
            category=item["category"],
            location=item["location"],
            description=item["description"],
            image_b64=img_b64,
            verification_question=item["verification_question"],
            is_demo=True,
            db_path=db_path,
        )

    return len(demo_posts), f"Loaded {len(demo_posts)} demo campus items with 3 built-in Auto-Match pairs!"
