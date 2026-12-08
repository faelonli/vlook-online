#!/usr/bin/env python3
"""Build or check self-contained Typora themes from the published stylesheets."""
import argparse
import os
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BRANDING = '\n.sidebar-content:before{content:"VLOOK™ •• live";font-style:italic;}\n'
COMPATIBILITY_NOTE = "/* Appearance preferences are included in the main theme stylesheet. */\n"


def build_outputs(root):
    """Read and validate every source before changing any generated file."""
    overrides = (root / "customizations/hope.css").read_text(encoding="utf-8")
    if not overrides.strip():
        raise ValueError("Appearance overrides are empty")
    outputs = {}
    for name in ("hope", "hope-light", "hope-dark"):
        source = root / "V2026.10.1" / f"vlook-{name}.css"
        css = source.read_text(encoding="utf-8")
        if not css.endswith(overrides):
            raise ValueError(f"{source}: missing or outdated appearance overrides")
        if "@import" in css.lower():
            raise ValueError(f"{source}: local themes must not import online styles")
        outputs[root / "typora-themes" / f"vlook-live-{name}.css"] = css + BRANDING
        outputs[root / "typora-themes" / f"vlook-live-{name}.user.css"] = COMPATIBILITY_NOTE
    return outputs


def sync(root, check=False):
    outputs = build_outputs(root)
    changed = [path for path, value in outputs.items()
               if not path.exists() or path.read_bytes() != value.encode("utf-8")]
    if check:
        if changed:
            raise ValueError("Generated themes differ: " + ", ".join(p.name for p in changed))
        return

    # Stage all files first; readers see either the old or complete new file.
    staged = {}
    try:
        for path in changed:
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
                staged[path] = Path(file.name)
                file.write(outputs[path].encode("utf-8"))
                file.flush()
                os.fsync(file.fileno())
            staged[path].chmod(0o644)
        for path, temporary in staged.items():
            os.replace(temporary, path)
    finally:
        for temporary in staged.values():
            temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check without writing files")
    options = parser.parse_args()
    try:
        sync(ROOT, check=options.check)
    except (OSError, UnicodeError, ValueError) as error:
        parser.exit(1, f"Theme validation failed: {error}\n")
