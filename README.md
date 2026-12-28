# CampusFind — Campus Lost & Found Board with Auto-Match

A modern, mobile-friendly Campus Lost & Found web application built with **Python, Streamlit, SQLite, Pillow, and Google Gemini API (`google-genai`)**.

## Features

- **Student Sign-In with Demo OTP:** Enter Name, Campus, and 10-digit Mobile Number to generate a 6-digit OTP (2-minute expiry) with commented hooks for Twilio / Fast2SMS.
- **Auto-Match Engine (`matcher.py`):** Scores opposite-type open posts using Category (`+40`), Campus Location (`+30`), and stop-word-filtered Keyword Overlap (up to `+30`). Optional **Gemini 2.5 Flash** semantic boost matches synonyms like *"earbuds" ↔ "AirPods"* or *"power bank" ↔ "charger"*.
- **Dual Minimal Themes (`theme.py`):** Toggle between **Deep Pine & Sage (Dark)** and **Warm Linen & Teal (Light)** with a muted mid-tone stone-slate 4-way navigation toggle.
- **Safe Claim & WhatsApp Handover:** Finders can set an optional Verification Question to prevent fake claims. Approving a claim unlocks a 1-tap WhatsApp contact link (`https://wa.me/91...`).
- **Productivity Extras:** Edit posts, bookmark/save items, share formatted WhatsApp group notices, filter by `High Match` / `With Photo` / `Saved`, sort (`Newest`, `Best Match`, `Urgent First`, `Oldest`, `Title A–Z`), date lost/found tracking, and urgent badges.
- **1-Click Demo Kit:** Load 10 realistic Indian campus items with 3 built-in Lost↔Found match pairs from the sidebar.

## Project Structure

- `app.py` — Main Streamlit app (auth gate, KPI dashboard, boards, claim workflow, dialogs)
- `db.py` — SQLite layer (`users`, `posts`, `claims`, `bookmarks`), additive migrations, Pillow image compression & demo art generator
- `matcher.py` — Weighted rule-based Auto-Match engine with optional Gemini semantic matching
- `theme.py` — Custom dual-theme CSS design system
- `requirements.txt` — Python dependencies

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

*(Optional: set `GEMINI_API_KEY` as an environment variable or paste your key in the sidebar to enable Gemini semantic matching.)*
