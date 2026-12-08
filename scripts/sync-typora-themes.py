#!/usr/bin/env python3
"""Build self-contained Typora themes from the published Hope stylesheets."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
themes = root / "typora-themes"
branding = '\n.sidebar-content:before{content:"VLOOK™ •• live";font-style:italic;}\n'
compatibility_note = "/* Appearance preferences are included in the main theme stylesheet. */\n"

for name in ("hope", "hope-light", "hope-dark"):
    source = root / "V2026.10.1" / f"vlook-{name}.css"
    (themes / f"vlook-live-{name}.css").write_text(source.read_text() + branding)
    (themes / f"vlook-live-{name}.user.css").write_text(compatibility_note)
