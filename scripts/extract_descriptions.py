# -*- coding: utf-8 -*-
r"""
Extracts localized <description> strings across all 9 languages from:
  - D:\golang\RWoM\RWoM\Languages\
  - D:\golang\RWoM\RWoM\v1.7\Languages\
  - All 14 RWOM-* addons
Writes D:\golang\RWoM\RWoM-Wiki\data\descriptions.json (used to localize Item,
Building, Weapon, Apparel, Scroll, and Spell pages straight from mod XML).
"""
from __future__ import annotations
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

RWOM_ROOT = Path(r"D:\golang\RWoM\RWoM")
OUT_PATH = Path(r"D:\golang\RWoM\RWoM-Wiki\data\descriptions.json")

LANG_MAP = {
    "English": "en",
    "Russian": "ru",
    "ChineseSimplified": "zh",
    "Japanese": "ja",
    "Portuguese": "pt",
    "PortugueseBrazilian": "pt-BR",
    "Spanish": "es",
    "Turkish": "tr",
    "Ukrainian": "uk",
}

SKIP = {".git", "bin", "obj", "Source", "Textures", "Sounds", "Assemblies", "tests", "docs"}


def clean(s: str) -> str:
    s = (s or "").replace("\\n", "\n")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def safe_xml(p: Path):
    try:
        return ET.fromstring(p.read_text(encoding="utf-8-sig", errors="replace"))
    except Exception:
        return None


def scan_dir(base: Path, out: dict[str, dict[str, str]], is_lang_root: bool = False):
    if not base.exists():
        return
    # EN from Defs/
    if not is_lang_root:
        for xp in sorted(base.rglob("*.xml")):
            parts = xp.relative_to(base).parts
            if any(x in SKIP for x in parts) or "Defs" not in parts or "Languages" in parts:
                continue
            r = safe_xml(xp)
            if r is None or r.tag != "Defs":
                continue
            for c in r:
                if c.attrib.get("Abstract", "").lower() == "true":
                    continue
                dn = (c.findtext("defName") or "").strip()
                if not dn:
                    continue
                d = clean(c.findtext("description") or "")
                if not d and c.tag == "TraitDef":
                    deg = c.find("degreeDatas/li/description")
                    if deg is not None and deg.text:
                        d = clean(deg.text)
                if d:
                    out.setdefault(dn, {})["en"] = d

    # 9 languages from DefInjected/
    for xp in sorted(base.rglob("*.xml")):
        parts = xp.relative_to(base).parts
        if any(x in SKIP for x in parts):
            continue
        if is_lang_root:
            if "DefInjected" not in parts or len(parts) < 2:
                continue
            folder = parts[0]
        else:
            if "Languages" not in parts or "DefInjected" not in parts:
                continue
            idx = parts.index("Languages")
            if idx + 1 >= len(parts):
                continue
            folder = parts[idx + 1]
        code = LANG_MAP.get(folder)
        if not code:
            continue
        r = safe_xml(xp)
        if r is None:
            continue
        for c in r:
            if not c.text or not c.tag.endswith(".description"):
                continue
            dn = c.tag[:-12].split(".degreeDatas.", 1)[0]
            v = clean(c.text)
            if dn and v:
                out.setdefault(dn, {})[code] = v


def main():
    out: dict[str, dict[str, str]] = {}
    scan_dir(RWOM_ROOT / "Languages", out, is_lang_root=True)
    scan_dir(RWOM_ROOT / "Defs", out)
    scan_dir(RWOM_ROOT / "v1.7", out)
    for d in sorted(RWOM_ROOT.iterdir()):
        if d.is_dir() and d.name.startswith("RWOM-"):
            scan_dir(d, out)

    compact = {}
    for dn, m in sorted(out.items()):
        if not m:
            continue
        en = m.get("en", "")
        entry = {"en": en} if en else {}
        for code in LANG_MAP.values():
            if code == "en":
                continue
            v = m.get(code)
            if v and v != en:
                entry[code] = v
        if len(entry) > 1 or ("en" in entry and entry["en"]):
            compact[dn] = entry

    OUT_PATH.write_text(json.dumps(compact, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    multi = sum(1 for v in compact.values() if len(v) >= 5)
    print(f"Wrote {OUT_PATH}: {len(compact)} defNames ({multi} with >=5 languages), {OUT_PATH.stat().st_size/1024:.1f} KB")


if __name__ == "__main__":
    main()
