"""Modern dual-theme CSS design system for CampusFind.

Dark Mode:  Deep Pine & Sage      (Pine Charcoal + Coastal Teal + Terracotta)
Light Mode: Warm Linen & Teal     (Warm Paper + Forest Teal + Terracotta)
"""

from __future__ import annotations


def get_palette(dark_mode: bool) -> dict[str, str]:
    """Return refined, high-contrast color tokens for the active theme."""
    if dark_mode:
        return {
            "name": "Deep Pine & Sage",
            "bg": "#0B1214",
            "bg_mesh": (
                "radial-gradient(900px 460px at 8% -6%, rgba(20, 184, 166, 0.16), transparent 60%), "
                "radial-gradient(760px 420px at 95% 4%, rgba(224, 122, 95, 0.11), transparent 58%), "
                "radial-gradient(640px 400px at 50% 100%, rgba(52, 211, 153, 0.08), transparent 62%)"
            ),
            "surface": "#131D20",
            "surface_glass": "rgba(19, 29, 32, 0.82)",
            "surface_alt": "#1A272B",
            "sidebar_bg": "#0F181B",
            "border": "rgba(220, 238, 234, 0.10)",
            "border_strong": "rgba(20, 184, 166, 0.45)",
            "text": "#F2F6F5",
            "text_soft": "#CED8D6",
            "muted": "#8FA2A0",
            "accent": "#14B8A6",
            "accent_2": "#0D9488",
            "accent_grad": "linear-gradient(135deg, #14B8A6 0%, #0D9488 100%)",
            "accent_grad_hover": "linear-gradient(135deg, #2DD4BF 0%, #14B8A6 100%)",
            "accent_soft": "rgba(20, 184, 166, 0.15)",
            "accent_text": "#FFFFFF",
            "input_bg": "#0F181B",
            "lost": "#F26B6B",
            "lost_soft": "rgba(242, 107, 107, 0.15)",
            "found": "#34D399",
            "found_soft": "rgba(52, 211, 153, 0.15)",
            "match": "#E07A5F",
            "match_2": "#F59E0B",
            "match_grad": "linear-gradient(135deg, #E07A5F 0%, #F59E0B 100%)",
            "match_soft": "rgba(224, 122, 95, 0.14)",
            "reunited": "#38BDF8",
            "reunited_soft": "rgba(56, 189, 248, 0.15)",
            "pill_bg": "rgba(220, 238, 234, 0.08)",
            "pill_border": "rgba(220, 238, 234, 0.11)",
            "pill_text": "#DCE6E4",
            "shadow": "0 16px 40px -12px rgba(0, 0, 0, 0.60)",
            "shadow_hover": "0 20px 44px -10px rgba(20, 184, 166, 0.22)",
            "hero_bg": (
                "linear-gradient(135deg, rgba(20, 184, 166, 0.16) 0%, "
                "rgba(19, 29, 32, 0.94) 54%, rgba(224, 122, 95, 0.12) 100%)"
            ),
            "chip_track": "rgba(220, 238, 234, 0.10)",
            "nav_track": "#3D4648",
            "nav_border": "rgba(220, 238, 234, 0.15)",
            "nav_text": "#D4DFDD",
            "nav_hover": "rgba(255, 255, 255, 0.09)",
            "nav_active": "#5D696B",
            "nav_active_border": "rgba(255, 255, 255, 0.22)",
            "nav_active_text": "#FFFFFF",
            "wa_bg": "linear-gradient(135deg, #16A34A 0%, #059669 100%)",
            "divider": "rgba(220, 238, 234, 0.09)",
        }

    return {
        "name": "Warm Linen & Teal",
        "bg": "#F5F3EE",
        "bg_mesh": (
            "radial-gradient(900px 440px at 6% -6%, rgba(15, 118, 110, 0.09), transparent 60%), "
            "radial-gradient(760px 400px at 96% 2%, rgba(194, 98, 58, 0.08), transparent 58%), "
            "radial-gradient(640px 360px at 50% 100%, rgba(21, 128, 61, 0.05), transparent 62%)"
        ),
        "surface": "#FFFFFF",
        "surface_glass": "rgba(255, 255, 255, 0.88)",
        "surface_alt": "#EFECE4",
        "sidebar_bg": "#FCFBF8",
        "border": "#E2DED5",
        "border_strong": "rgba(15, 118, 110, 0.38)",
        "text": "#162122",
        "text_soft": "#344446",
        "muted": "#647475",
        "accent": "#0F766E",
        "accent_2": "#0D9488",
        "accent_grad": "linear-gradient(135deg, #0F766E 0%, #0D9488 100%)",
        "accent_grad_hover": "linear-gradient(135deg, #115E59 0%, #0F766E 100%)",
        "accent_soft": "rgba(15, 118, 110, 0.10)",
        "accent_text": "#FFFFFF",
        "input_bg": "#FCFBF8",
        "lost": "#D94E4E",
        "lost_soft": "rgba(217, 78, 78, 0.10)",
        "found": "#15803D",
        "found_soft": "rgba(21, 128, 61, 0.10)",
        "match": "#C2623A",
        "match_2": "#D97706",
        "match_grad": "linear-gradient(135deg, #C2623A 0%, #D97706 100%)",
        "match_soft": "rgba(194, 98, 58, 0.09)",
        "reunited": "#0369A1",
        "reunited_soft": "rgba(3, 105, 161, 0.10)",
        "pill_bg": "#EFECE4",
        "pill_border": "#DDD7C9",
        "pill_text": "#2E3F40",
        "shadow": "0 12px 32px -12px rgba(22, 33, 34, 0.10)",
        "shadow_hover": "0 18px 36px -10px rgba(15, 118, 110, 0.18)",
        "hero_bg": (
            "linear-gradient(135deg, #FFFFFF 0%, #EDF5F3 56%, #FBF2EC 100%)"
        ),
        "chip_track": "#E2DED5",
        "nav_track": "#D5D8D6",
        "nav_border": "#BFC5C2",
        "nav_text": "#394446",
        "nav_hover": "rgba(255, 255, 255, 0.45)",
        "nav_active": "#5D696B",
        "nav_active_border": "#505B5D",
        "nav_active_text": "#FFFFFF",
        "wa_bg": "linear-gradient(135deg, #059669 0%, #10B981 100%)",
        "divider": "#E2DED5",
    }


def generate_css(dark_mode: bool = True) -> str:
    """Generate complete modern CSS for CampusFind."""
    p = get_palette(dark_mode)
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

:root {{
    --cf-bg: {p['bg']};
    --cf-surface: {p['surface']};
    --cf-surface-glass: {p['surface_glass']};
    --cf-surface-alt: {p['surface_alt']};
    --cf-border: {p['border']};
    --cf-border-strong: {p['border_strong']};
    --cf-text: {p['text']};
    --cf-text-soft: {p['text_soft']};
    --cf-muted: {p['muted']};
    --cf-accent: {p['accent']};
    --cf-accent-2: {p['accent_2']};
    --cf-accent-soft: {p['accent_soft']};
    --cf-lost: {p['lost']};
    --cf-lost-soft: {p['lost_soft']};
    --cf-found: {p['found']};
    --cf-found-soft: {p['found_soft']};
    --cf-match: {p['match']};
    --cf-match-soft: {p['match_soft']};
    --cf-reunited: {p['reunited']};
    --cf-reunited-soft: {p['reunited_soft']};
    --cf-shadow: {p['shadow']};
    --cf-shadow-hover: {p['shadow_hover']};
    --cf-font-display: 'Plus Jakarta Sans', 'Inter', -apple-system, sans-serif;
    --cf-font-body: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    --cf-font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
}}

/* Hide default Streamlit chrome while KEEPING header visible for mobile sidebar toggle */
#MainMenu {{ visibility: hidden !important; display: none !important; }}
footer {{ visibility: hidden !important; display: none !important; }}
[data-testid="stToolbar"] {{ visibility: hidden !important; display: none !important; }}
[data-testid="stDecoration"] {{ display: none !important; }}
[data-testid="stStatusWidget"] {{ display: none !important; }}

header[data-testid="stHeader"] {{
    background: transparent !important;
    border-bottom: none !important;
    pointer-events: none !important;
}}
header[data-testid="stHeader"] button {{
    color: var(--cf-text) !important;
    pointer-events: auto !important;
}}

/* App background with soft ambient mesh glow */
html, body {{
    color-scheme: {'dark' if dark_mode else 'light'};
    background-color: var(--cf-bg) !important;
}}
.stApp,
[data-testid="stAppViewContainer"] {{
    background-color: var(--cf-bg) !important;
    background-image: {p['bg_mesh']} !important;
    background-attachment: fixed !important;
    color: var(--cf-text) !important;
    font-family: var(--cf-font-body) !important;
}}
[data-testid="stMain"] {{
    background: transparent !important;
}}

.block-container {{
    padding-top: 2.9rem !important;
    padding-bottom: 3.4rem !important;
    max-width: 1240px !important;
}}

/* Top-right theme switcher bar */
.cf-topbar-brand {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-family: var(--cf-font-display);
    padding: 4px 0;
}}
.cf-topbar-dot {{
    width: 9px;
    height: 9px;
    border-radius: 999px;
    background: {p['accent_grad']};
    display: inline-block;
}}
.cf-topbar-title {{
    font-weight: 800;
    font-size: 0.96rem;
    color: var(--cf-text);
    letter-spacing: -0.02em;
}}
.cf-topbar-mode {{
    font-size: 0.78rem;
    font-weight: 500;
    color: var(--cf-muted);
}}
.st-key-theme_switch_top {{
    position: relative;
    z-index: 999999 !important;
}}
.st-key-theme_switch_top button {{
    background-color: {p['nav_track']} !important;
    border: 1px solid {p['nav_border']} !important;
    border-radius: 999px !important;
    color: {p['nav_active_text'] if dark_mode else '#162122'} !important;
    font-family: var(--cf-font-display) !important;
    font-weight: 700 !important;
    font-size: 0.82rem !important;
    padding: 6px 14px !important;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.12) !important;
}}
.st-key-theme_switch_top button p,
.st-key-theme_switch_top button span {{
    color: {p['nav_active_text'] if dark_mode else '#162122'} !important;
}}
.st-key-theme_switch_top button:hover {{
    background-color: {p['nav_active']} !important;
    border-color: {p['nav_active_border']} !important;
}}
.st-key-theme_switch_top button:hover p,
.st-key-theme_switch_top button:hover span {{
    color: #FFFFFF !important;
}}

/* Typography defaults (scoped so buttons, badges, and alerts retain exact contrast) */
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h4 {{
    font-family: var(--cf-font-display) !important;
    color: var(--cf-text);
    letter-spacing: -0.025em;
}}
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li {{
    color: var(--cf-text-soft);
}}
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {{
    color: var(--cf-muted) !important;
}}
label[data-testid="stWidgetLabel"] p,
label[data-testid="stWidgetLabel"] span {{
    color: var(--cf-text) !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
}}

/* Sidebar */
section[data-testid="stSidebar"] {{
    background-color: {p['sidebar_bg']} !important;
    border-right: 1px solid var(--cf-border) !important;
}}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] label[data-testid="stWidgetLabel"] p {{
    color: var(--cf-text) !important;
}}
section[data-testid="stSidebar"] hr {{
    border-color: var(--cf-divider) !important;
    margin: 0.9rem 0 !important;
}}
hr {{
    border-color: var(--cf-divider) !important;
}}

/* Elevated containers */
[data-testid="stVerticalBlockBorderWrapper"] {{
    background-color: var(--cf-surface) !important;
    border: 1px solid var(--cf-border) !important;
    border-radius: 18px !important;
    box-shadow: var(--cf-shadow) !important;
}}

/* Inputs, Textareas, Selectboxes */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {{
    background-color: {p['input_bg']} !important;
    color: var(--cf-text) !important;
    border: 1px solid var(--cf-border) !important;
    border-radius: 12px !important;
    font-family: var(--cf-font-body) !important;
    font-size: 0.92rem !important;
    transition: border-color 0.16s ease, box-shadow 0.16s ease !important;
}}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {{
    color: var(--cf-muted) !important;
    opacity: 0.82 !important;
}}
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {{
    border-color: var(--cf-accent) !important;
    box-shadow: 0 0 0 3px var(--cf-accent-soft) !important;
}}

[data-testid="stSelectbox"] > div > div {{
    background-color: {p['input_bg']} !important;
    color: var(--cf-text) !important;
    border: 1px solid var(--cf-border) !important;
    border-radius: 12px !important;
}}
[data-testid="stSelectbox"] svg {{
    fill: var(--cf-muted) !important;
}}
[data-baseweb="popover"] ul,
[data-baseweb="menu"] {{
    background-color: var(--cf-surface) !important;
    border: 1px solid var(--cf-border) !important;
    border-radius: 12px !important;
    box-shadow: var(--cf-shadow) !important;
}}
[data-baseweb="menu"] li {{
    color: var(--cf-text) !important;
}}
[data-baseweb="menu"] li:hover {{
    background-color: var(--cf-surface-alt) !important;
}}

[data-testid="stFileUploader"] section {{
    background-color: {p['input_bg']} !important;
    border: 1.5px dashed var(--cf-border-strong) !important;
    border-radius: 14px !important;
}}
[data-testid="stFileUploader"] section * {{
    color: var(--cf-text-soft) !important;
}}

/* Primary Gradient Buttons */
button[kind="primary"],
[data-testid="baseButton-primary"],
[data-testid="stBaseButton-primary"],
[data-testid="stFormSubmitButton"] button {{
    background: {p['accent_grad']} !important;
    color: {p['accent_text']} !important;
    border: none !important;
    border-radius: 12px !important;
    font-family: var(--cf-font-display) !important;
    font-weight: 700 !important;
    font-size: 0.9rem !important;
    letter-spacing: -0.01em !important;
    box-shadow: 0 6px 18px -6px var(--cf-accent) !important;
    transition: transform 0.14s ease, box-shadow 0.16s ease, filter 0.14s ease !important;
}}
button[kind="primary"] p,
button[kind="primary"] span,
[data-testid="baseButton-primary"] p,
[data-testid="baseButton-primary"] span,
[data-testid="stFormSubmitButton"] button p,
[data-testid="stFormSubmitButton"] button span {{
    color: {p['accent_text']} !important;
}}
button[kind="primary"]:hover,
[data-testid="stFormSubmitButton"] button:hover {{
    background: {p['accent_grad_hover']} !important;
    transform: translateY(-1px);
    box-shadow: 0 10px 22px -6px var(--cf-accent) !important;
}}

/* Secondary Buttons */
button[kind="secondary"],
[data-testid="baseButton-secondary"],
[data-testid="stBaseButton-secondary"] {{
    background-color: var(--cf-surface) !important;
    color: var(--cf-text) !important;
    border: 1px solid var(--cf-border) !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    font-size: 0.86rem !important;
    transition: border-color 0.14s ease, background-color 0.14s ease, transform 0.14s ease !important;
}}
button[kind="secondary"] p,
button[kind="secondary"] span,
[data-testid="stBaseButton-secondary"] p,
[data-testid="stBaseButton-secondary"] span {{
    color: var(--cf-text) !important;
}}
button[kind="secondary"]:hover {{
    border-color: var(--cf-accent) !important;
    background-color: var(--cf-accent-soft) !important;
    transform: translateY(-1px);
}}

/* WhatsApp Link Button */
[data-testid="stLinkButton"] a {{
    background: {p['wa_bg']} !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    box-shadow: 0 6px 16px -6px rgba(16, 185, 129, 0.55) !important;
    text-decoration: none !important;
}}
[data-testid="stLinkButton"] a * {{
    color: #FFFFFF !important;
}}
[data-testid="stLinkButton"] a:hover {{
    filter: brightness(1.06);
    transform: translateY(-1px);
}}

/* Modern Segmented Control (Minimal Mid-Tone Stone-Slate Palette) */
[data-testid="stSegmentedControl"] > div {{
    background-color: {p['nav_track']} !important;
    border: 1px solid {p['nav_border']} !important;
    border-radius: 13px !important;
    padding: 4px !important;
    gap: 4px !important;
}}
[data-testid="stSegmentedControl"] button {{
    background: transparent !important;
    border: 1px solid transparent !important;
    border-radius: 9px !important;
    font-family: var(--cf-font-display) !important;
    font-weight: 600 !important;
    font-size: 0.83rem !important;
    color: {p['nav_text']} !important;
    transition: background-color 0.16s ease, color 0.16s ease, border-color 0.16s ease !important;
}}
[data-testid="stSegmentedControl"] button p,
[data-testid="stSegmentedControl"] button span {{
    color: {p['nav_text']} !important;
}}
[data-testid="stSegmentedControl"] button:hover {{
    background-color: {p['nav_hover']} !important;
}}
[data-testid="stSegmentedControl"] button[aria-pressed="true"],
[data-testid="stSegmentedControl"] button[aria-checked="true"] {{
    background-color: {p['nav_active']} !important;
    border-color: {p['nav_active_border']} !important;
    color: {p['nav_active_text']} !important;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.14) !important;
}}
[data-testid="stSegmentedControl"] button[aria-pressed="true"] *,
[data-testid="stSegmentedControl"] button[aria-checked="true"] * {{
    color: {p['nav_active_text']} !important;
}}

/* Primary 4-Way Navigation Toggle (Lost / Found / Report / Claims & Posts) */
.st-key-main_nav_toggle {{
    margin-bottom: 14px !important;
}}
.st-key-main_nav_toggle [data-testid="stSegmentedControl"] > div {{
    width: 100% !important;
    display: flex !important;
    flex-wrap: wrap !important;
    border-radius: 16px !important;
    padding: 5px !important;
    gap: 6px !important;
    background-color: {p['nav_track']} !important;
    border: 1px solid {p['nav_border']} !important;
    box-shadow: inset 0 1px 2px rgba(0, 0, 0, 0.08) !important;
}}
.st-key-main_nav_toggle [data-testid="stSegmentedControl"] button {{
    flex: 1 1 0 !important;
    min-width: 130px !important;
    padding: 10px 14px !important;
    font-size: 0.90rem !important;
    border-radius: 11px !important;
    letter-spacing: -0.01em !important;
}}

/* Fallback Navigation Tabs (also styled in the same minimal mid-tone palette) */
[data-testid="stTabs"] [role="tablist"] {{
    gap: 6px;
    background-color: {p['nav_track']} !important;
    border: 1px solid {p['nav_border']} !important;
    border-radius: 16px !important;
    padding: 5px !important;
    margin-bottom: 14px !important;
    flex-wrap: wrap;
}}
[data-testid="stTabs"] button[role="tab"] {{
    background: transparent !important;
    border: 1px solid transparent !important;
    border-radius: 11px !important;
    padding: 9px 16px !important;
    font-family: var(--cf-font-display) !important;
    font-weight: 600 !important;
    font-size: 0.89rem !important;
    color: {p['nav_text']} !important;
    transition: all 0.16s ease !important;
}}
[data-testid="stTabs"] button[role="tab"]:hover {{
    background-color: {p['nav_hover']} !important;
}}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
    background-color: {p['nav_active']} !important;
    border-color: {p['nav_active_border']} !important;
    color: {p['nav_active_text']} !important;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.14) !important;
}}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] * {{
    color: {p['nav_active_text']} !important;
}}
[data-testid="stTabs"] [data-baseweb="tab-highlight"] {{
    display: none !important;
}}

/* Expanders */
[data-testid="stExpander"] {{
    background-color: var(--cf-surface-alt) !important;
    border: 1px solid var(--cf-border) !important;
    border-radius: 12px !important;
    margin-top: 6px !important;
    overflow: hidden;
}}
[data-testid="stExpander"] summary {{
    color: var(--cf-text) !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
}}
[data-testid="stExpander"] summary p {{
    color: var(--cf-text) !important;
}}

/* Dialog */
[data-testid="stDialog"] [role="dialog"] {{
    background-color: var(--cf-surface) !important;
    border: 1px solid var(--cf-border) !important;
    border-radius: 20px !important;
    box-shadow: var(--cf-shadow) !important;
}}

/* Toggle track */
[data-testid="stToggle"] label p {{
    color: var(--cf-text) !important;
    font-weight: 600 !important;
}}

/* Alerts contrast polish */
[data-testid="stAlert"] {{
    border-radius: 12px !important;
    border-width: 1px !important;
}}

/* ===================================================================== */
/* Custom CampusFind Components                                          */
/* ===================================================================== */

@keyframes cf-pulse {{
    0%, 100% {{ opacity: 1; transform: scale(1); }}
    50% {{ opacity: 0.55; transform: scale(1.22); }}
}}

.cf-live-dot {{
    width: 8px;
    height: 8px;
    border-radius: 999px;
    background-color: var(--cf-reunited);
    display: inline-block;
    animation: cf-pulse 2s infinite ease-in-out;
    box-shadow: 0 0 8px var(--cf-reunited);
}}

/* Brand mark in sidebar */
.cf-brand {{
    display: flex;
    align-items: center;
    gap: 11px;
    margin-bottom: 4px;
}}
.cf-brand-icon {{
    width: 40px;
    height: 40px;
    border-radius: 12px;
    background: {p['accent_grad']};
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.15rem;
    font-weight: 800;
    color: #FFFFFF;
    box-shadow: 0 6px 16px -4px var(--cf-accent);
    flex-shrink: 0;
}}
.cf-brand-name {{
    font-family: var(--cf-font-display);
    font-size: 1.22rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: var(--cf-text);
    line-height: 1.1;
}}
.cf-brand-tag {{
    font-size: 0.72rem;
    color: var(--cf-muted);
    font-weight: 500;
    margin-top: 2px;
}}

/* Sidebar User Profile Card */
.cf-profile-card {{
    background-color: var(--cf-surface-alt);
    border: 1px solid var(--cf-border);
    border-radius: 14px;
    padding: 12px;
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 10px;
}}
.cf-avatar {{
    width: 38px;
    height: 38px;
    border-radius: 12px;
    background: {p['accent_grad']};
    color: #FFFFFF;
    font-family: var(--cf-font-display);
    font-weight: 800;
    font-size: 0.92rem;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}}
.cf-profile-name {{
    font-weight: 700;
    font-size: 0.90rem;
    color: var(--cf-text);
    line-height: 1.2;
}}
.cf-profile-sub {{
    font-size: 0.74rem;
    color: var(--cf-muted);
    line-height: 1.3;
}}

/* Dashboard Hero */
.cf-hero {{
    background: {p['hero_bg']};
    border: 1px solid var(--cf-border);
    border-radius: 22px;
    padding: 24px 28px;
    margin-bottom: 16px;
    box-shadow: var(--cf-shadow);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 18px;
    flex-wrap: wrap;
}}
.cf-hero-eyebrow {{
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-size: 0.74rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--cf-accent);
    margin-bottom: 8px;
}}
.cf-hero-title {{
    font-family: var(--cf-font-display);
    font-size: 1.85rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    color: var(--cf-text);
    margin: 0 0 6px 0;
    line-height: 1.12;
}}
.cf-hero-accent {{
    background: {p['accent_grad']};
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}}
.cf-hero-sub {{
    font-size: 0.93rem;
    color: var(--cf-muted);
    margin: 0;
    max-width: 560px;
}}
.cf-hero-status {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background-color: var(--cf-surface-glass);
    border: 1px solid var(--cf-border);
    border-radius: 999px;
    padding: 8px 16px;
    font-size: 0.80rem;
    font-weight: 700;
    color: var(--cf-text);
    backdrop-filter: blur(8px);
}}

/* Bento KPI Strip */
.cf-kpi-grid {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 14px;
    margin-bottom: 18px;
}}
@media (max-width: 720px) {{
    .cf-kpi-grid {{
        grid-template-columns: 1fr;
    }}
}}
.cf-kpi-card {{
    background-color: var(--cf-surface);
    border: 1px solid var(--cf-border);
    border-radius: 18px;
    padding: 18px 20px;
    box-shadow: var(--cf-shadow);
    position: relative;
    overflow: hidden;
    transition: transform 0.16s ease, box-shadow 0.16s ease;
}}
.cf-kpi-card:hover {{
    transform: translateY(-2px);
    box-shadow: var(--cf-shadow-hover);
}}
.cf-kpi-bar {{
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
}}
.cf-kpi-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
}}
.cf-kpi-label {{
    font-size: 0.76rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--cf-muted);
    margin-bottom: 6px;
}}
.cf-kpi-value {{
    font-family: var(--cf-font-mono);
    font-size: 2.15rem;
    font-weight: 700;
    line-height: 1;
    color: var(--cf-text);
    font-variant-numeric: tabular-nums;
}}
.cf-kpi-hint {{
    font-size: 0.76rem;
    color: var(--cf-muted);
    margin-top: 6px;
}}
.cf-kpi-icon {{
    width: 48px;
    height: 48px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.35rem;
    flex-shrink: 0;
}}

/* Modern Marketplace Item Card */
.cf-card {{
    background-color: var(--cf-surface);
    border: 1px solid var(--cf-border);
    border-radius: 20px;
    overflow: hidden;
    box-shadow: var(--cf-shadow);
    margin-bottom: 10px;
    transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
}}
.cf-card:hover {{
    transform: translateY(-3px);
    border-color: var(--cf-border-strong);
    box-shadow: var(--cf-shadow-hover);
}}
.cf-media-wrap {{
    position: relative;
    width: 100%;
    height: 196px;
    overflow: hidden;
    background-color: var(--cf-surface-alt);
}}
.cf-card-img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    transition: transform 0.35s ease;
}}
.cf-card:hover .cf-card-img {{
    transform: scale(1.03);
}}
.cf-card-placeholder {{
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 3rem;
    background: linear-gradient(135deg, var(--cf-accent-soft) 0%, var(--cf-surface-alt) 100%);
}}
.cf-media-scrim {{
    position: absolute;
    inset: 0;
    background: linear-gradient(180deg, rgba(9, 9, 15, 0.32) 0%, transparent 40%, rgba(9, 9, 15, 0.68) 100%);
    pointer-events: none;
}}
.cf-media-top {{
    position: absolute;
    top: 12px;
    left: 12px;
    right: 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
}}
.cf-media-bottom {{
    position: absolute;
    bottom: 11px;
    left: 12px;
    right: 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
}}
.cf-glass-chip {{
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background: rgba(12, 12, 22, 0.64);
    border: 1px solid rgba(255, 255, 255, 0.18);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border-radius: 999px;
    padding: 4px 10px;
    font-size: 0.72rem;
    font-weight: 700;
    color: #FFFFFF;
    letter-spacing: 0.02em;
}}
.cf-card-body {{
    padding: 16px 18px 15px 18px;
}}
.cf-card-title {{
    font-family: var(--cf-font-display);
    font-size: 1.09rem;
    font-weight: 700;
    color: var(--cf-text);
    margin: 0 0 6px 0;
    line-height: 1.28;
    letter-spacing: -0.015em;
}}
.cf-card-tags {{
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px;
    margin-bottom: 9px;
}}
.cf-card-desc {{
    font-size: 0.86rem;
    color: var(--cf-muted);
    margin: 0 0 12px 0;
    line-height: 1.5;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
}}
.cf-card-footer {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding-top: 10px;
    border-top: 1px solid var(--cf-border);
    font-size: 0.76rem;
    color: var(--cf-muted);
}}
.cf-author-inline {{
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-weight: 600;
    color: var(--cf-text-soft);
}}
.cf-mini-avatar {{
    width: 22px;
    height: 22px;
    border-radius: 999px;
    background: var(--cf-accent-soft);
    color: var(--cf-accent);
    font-size: 0.65rem;
    font-weight: 800;
    display: inline-flex;
    align-items: center;
    justify-content: center;
}}

/* Status Badges & Pills */
.cf-badge {{
    display: inline-flex;
    align-items: center;
    gap: 5px;
    border-radius: 999px;
    padding: 4px 11px;
    font-size: 0.70rem;
    font-weight: 800;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: #FFFFFF;
}}
.cf-badge-lost {{
    background: linear-gradient(135deg, #F26B6B 0%, #D94E4E 100%);
    box-shadow: 0 4px 12px -4px rgba(217, 78, 78, 0.65);
}}
.cf-badge-found {{
    background: linear-gradient(135deg, #34D399 0%, #059669 100%);
    box-shadow: 0 4px 12px -4px rgba(5, 150, 105, 0.60);
}}
.cf-badge-reunited {{
    background: linear-gradient(135deg, #38BDF8 0%, #0369A1 100%);
    box-shadow: 0 4px 12px -4px rgba(3, 105, 161, 0.55);
}}
.cf-badge-urgent {{
    background: linear-gradient(135deg, #DC2626 0%, #C2410C 100%);
    box-shadow: 0 4px 10px -4px rgba(220, 38, 38, 0.6);
}}
.cf-reunited-strip {{
    background-color: var(--cf-reunited-soft);
    border: 1px solid var(--cf-border);
    border-radius: 14px;
    padding: 10px 16px;
    margin-bottom: 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    flex-wrap: wrap;
    font-size: 0.84rem;
    color: var(--cf-text);
}}
.cf-badge-match {{
    background: {p['match_grad']};
    color: #FFFFFF;
    font-family: var(--cf-font-mono);
    font-weight: 700;
    box-shadow: 0 4px 14px -4px rgba(255, 107, 53, 0.7);
}}
.cf-pill {{
    display: inline-flex;
    align-items: center;
    gap: 4px;
    border-radius: 8px;
    padding: 3px 9px;
    font-size: 0.73rem;
    font-weight: 600;
    background-color: {p['pill_bg']};
    border: 1px solid {p['pill_border']};
    color: {p['pill_text']};
}}
.cf-pill-shield {{
    background-color: var(--cf-accent-soft);
    border: 1px solid var(--cf-border-strong);
    color: var(--cf-accent);
}}

/* Match Progress Bar & Row */
.cf-match-alert {{
    background: var(--cf-match-soft);
    border: 1.5px solid var(--cf-match);
    border-radius: 18px;
    padding: 18px 20px;
    margin: 10px 0 12px 0;
}}
.cf-match-alert-head {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    flex-wrap: wrap;
    margin-bottom: 6px;
}}
.cf-match-alert-title {{
    font-family: var(--cf-font-display);
    font-size: 1.12rem;
    font-weight: 800;
    color: var(--cf-text);
}}
.cf-match-row {{
    background-color: var(--cf-surface);
    border: 1px solid var(--cf-border);
    border-radius: 14px;
    padding: 12px 14px;
    margin-bottom: 8px;
}}
.cf-score-track {{
    width: 100%;
    height: 7px;
    border-radius: 999px;
    background-color: {p['chip_track']};
    overflow: hidden;
    margin: 8px 0 8px 0;
}}
.cf-score-fill {{
    height: 100%;
    border-radius: 999px;
    background: {p['match_grad']};
}}
.cf-reason-chips {{
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    margin-top: 6px;
}}
.cf-reason-chip {{
    font-size: 0.70rem;
    font-weight: 600;
    color: var(--cf-text-soft);
    background-color: var(--cf-surface-alt);
    border: 1px solid var(--cf-border);
    border-radius: 6px;
    padding: 2px 7px;
}}

/* Auth Showcase Split Screen */
.cf-auth-showcase {{
    background: {p['hero_bg']};
    border: 1px solid var(--cf-border);
    border-radius: 24px;
    padding: 32px 30px;
    box-shadow: var(--cf-shadow);
    height: 100%;
}}
.cf-auth-headline {{
    font-family: var(--cf-font-display);
    font-size: 2.35rem;
    font-weight: 800;
    letter-spacing: -0.035em;
    line-height: 1.08;
    color: var(--cf-text);
    margin: 14px 0 12px 0;
}}
.cf-feature-list {{
    display: flex;
    flex-direction: column;
    gap: 11px;
    margin: 22px 0;
}}
.cf-feature-item {{
    display: flex;
    align-items: flex-start;
    gap: 12px;
    background-color: var(--cf-surface-glass);
    border: 1px solid var(--cf-border);
    border-radius: 14px;
    padding: 12px 14px;
}}
.cf-feature-ico {{
    width: 34px;
    height: 34px;
    border-radius: 10px;
    background-color: var(--cf-accent-soft);
    color: var(--cf-accent);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1rem;
    flex-shrink: 0;
}}
.cf-feature-t {{
    font-family: var(--cf-font-display);
    font-weight: 700;
    font-size: 0.90rem;
    color: var(--cf-text);
}}
.cf-feature-d {{
    font-size: 0.80rem;
    color: var(--cf-muted);
    margin-top: 1px;
}}
.cf-preview-match {{
    background-color: var(--cf-surface);
    border: 1px solid var(--cf-border);
    border-radius: 16px;
    padding: 14px 16px;
    box-shadow: var(--cf-shadow);
}}

/* Step Indicator on Sign-In Card */
.cf-steps {{
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 12px;
}}
.cf-step {{
    font-size: 0.74rem;
    font-weight: 700;
    padding: 5px 12px;
    border-radius: 999px;
    border: 1px solid var(--cf-border);
    color: var(--cf-muted);
    background-color: var(--cf-surface-alt);
}}
.cf-step-active {{
    background: {p['accent_grad']};
    border-color: transparent;
    color: #FFFFFF;
}}
.cf-otp-banner {{
    background: var(--cf-match-soft);
    border: 1.5px solid var(--cf-match);
    border-radius: 16px;
    padding: 16px 18px;
    margin: 12px 0;
    text-align: center;
}}
.cf-otp-code {{
    font-family: var(--cf-font-mono);
    font-size: 2.05rem;
    font-weight: 700;
    letter-spacing: 0.30em;
    color: var(--cf-text);
    margin: 6px 0;
}}
.cf-otp-bar-track {{
    width: 100%;
    height: 5px;
    border-radius: 999px;
    background-color: {p['chip_track']};
    overflow: hidden;
    margin-top: 10px;
}}
.cf-otp-bar-fill {{
    height: 100%;
    border-radius: 999px;
    background: {p['match_grad']};
}}

/* Claim Card */
.cf-claim-card {{
    background-color: var(--cf-surface);
    border: 1px solid var(--cf-border);
    border-radius: 16px;
    padding: 16px 18px;
    margin-bottom: 10px;
    box-shadow: var(--cf-shadow);
}}
.cf-answer-box {{
    margin-top: 10px;
    padding: 11px 14px;
    border-radius: 12px;
    background-color: var(--cf-surface-alt);
    border: 1px solid var(--cf-border);
    font-size: 0.88rem;
    color: var(--cf-text);
}}

/* My Post Row */
.cf-mypost-row {{
    background-color: var(--cf-surface);
    border: 1px solid var(--cf-border);
    border-radius: 14px;
    padding: 12px 16px;
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
}}

/* Empty State */
.cf-empty {{
    background-color: var(--cf-surface);
    border: 1.5px dashed var(--cf-border);
    border-radius: 20px;
    padding: 44px 24px;
    text-align: center;
    margin: 14px 0;
}}
.cf-empty-icon {{
    width: 58px;
    height: 58px;
    border-radius: 18px;
    background-color: var(--cf-accent-soft);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 1.7rem;
    margin-bottom: 12px;
}}
.cf-empty-title {{
    font-family: var(--cf-font-display);
    font-size: 1.08rem;
    font-weight: 700;
    color: var(--cf-text);
}}
.cf-empty-sub {{
    font-size: 0.88rem;
    color: var(--cf-muted);
    margin-top: 5px;
}}
</style>
"""
