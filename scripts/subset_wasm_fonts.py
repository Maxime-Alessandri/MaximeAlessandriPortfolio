"""Subset embedded portfolio fonts for Qt WebAssembly builds."""

from __future__ import annotations

import re
import shutil
from pathlib import Path

from fontTools import subset

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "assets" / "fonts"
DST_DIR = ROOT / "assets" / "fonts_wasm"

TEXT_FONTS = [
    "CormorantGaramond[wght].ttf",
    "CormorantGaramond-Italic[wght].ttf",
    "Inter-VariableFont.ttf",
    "Inter-Italic-VariableFont.ttf",
    "JetBrainsMono-Regular.ttf",
    "JetBrainsMono-Bold.ttf",
]
ICON_FONT = "MaterialSymbolsOutlined.ttf"


def collect_source_codepoints() -> set[int]:
    codepoints: set[int] = set()
    # Base Latin, Latin-1 Supplement, General Punctuation, Arrows, Math, Box/Geometric Symbols
    ranges = [
        (0x0020, 0x007E),
        (0x00A0, 0x00FF),
        (0x2010, 0x2027),
        (0x2030, 0x2044),
        (0x2190, 0x21FF),
        (0x2200, 0x22FF),
        (0x2500, 0x27BF),
    ]
    for lo, hi in ranges:
        codepoints.update(range(lo, hi + 1))

    for ext in ("*.qml", "*.cpp", "*.h"):
        for path in ROOT.rglob(ext):
            if any(part.startswith("build") for part in path.parts):
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            for ch in text:
                codepoints.add(ord(ch))
    return codepoints


def collect_icon_strings() -> set[str]:
    icons: set[str] = set()
    # Scan QML files for iconName / icon properties and text bindings alongside fontIcon
    string_pat = re.compile(r'["\']([a-z][a-z0-9_]{1,40})["\']')
    for path in ROOT.rglob("*.qml"):
        if any(part.startswith("build") for part in path.parts):
            continue
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        for idx, line in enumerate(lines):
            window = "\n".join(lines[max(0, idx - 3) : min(len(lines), idx + 5)])
            if any(k in window for k in ("fontIcon", "iconName", "icon:", "icon ")):
                for m in string_pat.finditer(line):
                    icons.add(m.group(1))
    # Explicit safety set of common UI icons in the portfolio
    icons.update(
        {
            "light_mode",
            "dark_mode",
            "close",
            "warning",
            "view_in_ar",
            "arrow_forward",
            "arrow_downward",
            "check",
            "check_circle",
            "content_copy",
            "play_arrow",
            "pause",
            "replay",
            "science",
            "biotech",
            "precision_manufacturing",
            "grid_on",
            "analytics",
            "mail",
            "open_in_new",
            "verified",
            "terminal",
            "layers",
            "hub",
            "speed",
            "memory",
            "upload_file",
            "table_chart",
            "shopping_cart",
            "send",
            "auto_awesome",
        }
    )
    return icons


def subset_text_font(src: Path, dst: Path, unicodes: list[int]) -> None:
    options = subset.Options()
    options.layout_features = ["kern", "liga", "calt", "tnum", "lnum"]
    options.ignore_missing_unicodes = True
    options.ignore_missing_glyphs = True
    options.hinting = True
    options.drop_tables = ["DSIG"]

    font = subset.load_font(str(src), options)
    subsetter = subset.Subsetter(options)
    subsetter.populate(unicodes=unicodes)
    subsetter.subset(font)
    subset.save_font(font, str(dst), options)


def subset_icon_font(src: Path, dst: Path, icons: set[str]) -> None:
    text_blob = "".join(sorted(icons)) + "abcdefghijklmnopqrstuvwxyz0123456789_"
    options = subset.Options()
    options.layout_features = ["*"]
    options.ignore_missing_unicodes = True
    options.ignore_missing_glyphs = True
    options.drop_tables = ["DSIG"]

    font = subset.load_font(str(src), options)
    # Collect any glyph names reachable via GSUB ligatures from our icon strings
    subsetter = subset.Subsetter(options)
    subsetter.populate(text=text_blob)
    subsetter.subset(font)
    subset.save_font(font, str(dst), options)


def main() -> None:
    DST_DIR.mkdir(parents=True, exist_ok=True)
    unicodes = sorted(collect_source_codepoints())
    icons = collect_icon_strings()

    print(f"Collected {len(unicodes)} unique codepoints and {len(icons)} Material icon names.")

    total_before = 0
    total_after = 0

    for fname in TEXT_FONTS:
        src = SRC_DIR / fname
        dst = DST_DIR / fname
        if not src.exists():
            raise FileNotFoundError(src)
        subset_text_font(src, dst, unicodes)
        b = src.stat().st_size
        a = dst.stat().st_size
        total_before += b
        total_after += a
        print(f"  {fname}: {b / 1024:.1f} KB -> {a / 1024:.1f} KB ({100 * a / b:.1f}%)")

    icon_src = SRC_DIR / ICON_FONT
    icon_dst = DST_DIR / ICON_FONT
    try:
        subset_icon_font(icon_src, icon_dst, icons)
        b = icon_src.stat().st_size
        a = icon_dst.stat().st_size
        total_before += b
        total_after += a
        print(f"  {ICON_FONT}: {b / 1024:.1f} KB -> {a / 1024:.1f} KB ({100 * a / b:.1f}%)")
    except Exception as exc:
        print(f"  {ICON_FONT}: subsetting failed ({exc}), copying full font.")
        shutil.copy2(icon_src, icon_dst)

    print(
        f"Total font payload: {total_before / (1024 * 1024):.2f} MB -> "
        f"{total_after / (1024 * 1024):.2f} MB"
    )


if __name__ == "__main__":
    main()
