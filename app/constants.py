"""Lailara Design System v2 — color and typography constants.

Adapted from competitive-shelf-intelligence/app/constants.py.
Added SG_ORANGE, TOKYO_ROSE, and dark callout card tokens.
"""

from __future__ import annotations

# ============================================================
# Canvas and London greyscale
# ============================================================
CANVAS      = "#f5f3ee"   # London-100 warmed — page background
INK         = "#0d0d0d"   # London-5 — chart titles, primary headings
TEXT        = "#333333"   # London-20 — body text
TEXT_SEC    = "#595959"   # London-35 — axis text, subtitles, labels
REFERENCE   = "#666666"   # London-40 — median / benchmark lines
GREY_LIGHT  = "#d9d9d9"   # London-85 — gridlines, borders
WHITE       = "#ffffff"

# ============================================================
# Brand red (text and 1px rules only — never background fill)
# ============================================================
RED         = "#cc100a"   # Red-42

# ============================================================
# Chicago — accent blue
# ============================================================
CHICAGO     = "#1f2e7a"   # Chicago-20 — primary button, chart anchor
CHICAGO_LT  = "#8e9ad0"   # Chicago-70 — chart light pair

# ============================================================
# Hong Kong sequential teal (magnitude-ranked data)
# ============================================================
TEAL        = "#00775a"   # HK-35 — Lailara default evergreen
HK_DARK     = "#134838"   # HK-15
HK_LIGHT    = "#91bbaa"   # HK-70

# ============================================================
# Singapore (orange) — warning signal
# ============================================================
SG_ORANGE   = "#3a8fd0"   # Sky-55 — warnings, alert icons

# ============================================================
# Tokyo (berry/rose) — risk and negative signal
# ============================================================
TOKYO_ROSE  = "#b04468"   # Tokyo-40 — risk, severity, deadline critical

# ============================================================
# Deadline flag colors
# ============================================================
DEADLINE_PAST_DUE = "#7a0906"   # deep red — text on fail surface
DEADLINE_CRITICAL = TOKYO_ROSE  # < 14 days
DEADLINE_WARNING  = SG_ORANGE   # 14–28 days
DEADLINE_OK       = TEAL        # > 28 days or no stockout

# ============================================================
# Deadline flag surface fills (backgrounds — never data bars)
# ============================================================
SURFACE_FAIL    = "#fce8e7"   # Red-95 surface
SURFACE_WARN    = "#e4f2fe"   # Sky-95
SURFACE_PASS    = "#e1ede8"   # HK-95

# ============================================================
# Dark callout card
# ============================================================
CARD_BG     = "#12231d"              # Hong Kong-5
CARD_TEXT   = "#ffffff"
CARD_SEC    = "#d8d8d8"
CARD_MUTED  = "#9a9a9a"
CARD_BORDER = "rgba(255,255,255,0.12)"
CARD_ITEM   = "#ededed"

# ============================================================
# Typography
# ============================================================
FONT_SERIF  = "'Source Serif 4', Georgia, 'Times New Roman', serif"
FONT_SANS   = "'Source Sans 3', 'Source Sans Pro', 'Helvetica Neue', Helvetica, Arial, sans-serif"

# ============================================================
# Categorical chart palette
# ============================================================
CHART_PALETTE = [
    "#1f2e7a",  # Chicago-20
    "#195947",  # HK-20
    "#6f1037",  # Tokyo-20
    "#024671",  # Sky-20
    "#8e0b07",  # Red-20
    "#8e9ad0",  # Chicago-70
    "#91bbaa",  # HK-70
    "#ee91ab",  # Tokyo-70
]
