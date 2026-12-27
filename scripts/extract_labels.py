# -*- coding: utf-8 -*-
r"""
Extracts localized <label> values across all 9 supported RimWorld languages
from main RWoM, TorannMagic.Core, TorannMagic.Integrations, and all 14 RWOM-* addons.
Writes compact D:\golang\RWoM\RWoM-Wiki\data\labels.json:
  { "<defName>": { "en": "...", "ru": "...", ... }, ... }
Zero external dependencies. Every string comes straight from Defs / DefInjected XML.
"""
from __future__ import annotations
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

RWOM_ROOT = Path(r"D:\golang\RWoM\RWoM")
WIKI_ROOT = Path(r"D:\golang\RWoM\RWoM-Wiki")
OUT_PATH = WIKI_ROOT / "data" / "labels.json"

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

SKIP_PARTS = {".git", "bin", "obj", "Source", "Textures", "Sounds", "Assemblies", "tests", "docs"}


def safe_parse_xml(path: Path) -> ET.Element | None:
    try:
        raw = path.read_text(encoding="utf-8-sig", errors="replace")
        return ET.fromstring(raw)
    except Exception:
        return None


def clean_label(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "")).strip()


def should_skip(path: Path, base: Path) -> bool:
    rel_parts = path.relative_to(base).parts
    return any(p in SKIP_PARTS for p in rel_parts)


def collect_mod_labels(mod_dir: Path, labels: dict[str, dict[str, str]], descs: dict[str, dict[str, str]] | None = None):
    if not mod_dir.exists():
        return

    # 1. Scan all Defs/**/*.xml for English <defName> -> <label> (and optional <description>)
    for xml_path in sorted(mod_dir.rglob("*.xml")):
        if should_skip(xml_path, mod_dir):
            continue
        parts = xml_path.relative_to(mod_dir).parts
        if "Defs" in parts and "Languages" not in parts:
            root = safe_parse_xml(xml_path)
            if root is None or root.tag != "Defs":
                continue
            for child in root:
                if child.attrib.get("Abstract", "").lower() == "true":
                    continue
                dn = clean_label(child.findtext("defName") or "")
                if not dn:
                    continue
                lbl = clean_label(child.findtext("label") or "")
                if not lbl and child.tag == "TraitDef":
                    deg = child.find("degreeDatas/li/label")
                    if deg is not None and deg.text:
                        lbl = clean_label(deg.text)
                if lbl:
                    labels.setdefault(dn, {})["en"] = lbl
                if descs is not None:
                    dsc = clean_label(child.findtext("description") or "")
                    if dsc:
                        descs.setdefault(dn, {})["en"] = dsc

    # 2. Scan Languages/<Lang>/DefInjected/**/*.xml across all 9 languages
    # (RWoM/Languages is legacy base; v1.7/Languages overrides it where both exist)
    is_lang_root = mod_dir.name == "Languages"
    for xml_path in sorted(mod_dir.rglob("*.xml")):
        if should_skip(xml_path, mod_dir):
            continue
        parts = xml_path.relative_to(mod_dir).parts
        if is_lang_root:
            if "DefInjected" not in parts or len(parts) < 2:
                continue
            folder = parts[0]
        else:
            if "Languages" not in parts or "DefInjected" not in parts:
                continue
            lang_idx = parts.index("Languages")
            if lang_idx + 1 >= len(parts):
                continue
            folder = parts[lang_idx + 1]
        code = LANG_MAP.get(folder)
        if not code:
            continue
        root = safe_parse_xml(xml_path)
        if root is None:
            continue
        for child in root:
            if not child.text:
                continue
            tag = child.tag
            val = clean_label(child.text)
            if not val:
                continue
            if tag.endswith(".label"):
                dn = tag[:-6]
                if ".degreeDatas." in dn:
                    dn = dn.split(".degreeDatas.", 1)[0]
                if dn:
                    labels.setdefault(dn, {})[code] = val
            elif descs is not None and tag.endswith(".description"):
                dn = tag[:-12]
                if ".degreeDatas." in dn:
                    dn = dn.split(".degreeDatas.", 1)[0]
                if dn:
                    descs.setdefault(dn, {})[code] = val


def main():
    labels: dict[str, dict[str, str]] = {}
    descs: dict[str, dict[str, str]] = {}

    # Main mod: scan root Languages/ FIRST, then v1.7/ so v1.7 overrides legacy base
    main_sub_dirs = [
        RWOM_ROOT / "Languages",
        RWOM_ROOT / "Defs",
        RWOM_ROOT / "Common",
        RWOM_ROOT / "v1.7",
    ]
    for sd in main_sub_dirs:
        if sd.exists():
            collect_mod_labels(sd, labels, descs)

    # Core + Integrations + all 14 RWOM-* addons
    for extra_name in ("TorannMagic.Core", "TorannMagic.Integrations"):
        collect_mod_labels(RWOM_ROOT / extra_name, labels, descs)

    for d in sorted(RWOM_ROOT.iterdir()):
        if d.is_dir() and d.name.startswith("RWOM-"):
            collect_mod_labels(d, labels, descs)

    # Keep only entries with at least one non-empty label
    # For compact output, drop redundant non-EN values identical to EN only if EN exists
    compact: dict[str, dict[str, str]] = {}
    for dn in sorted(labels.keys()):
        entry = labels[dn]
        if not entry:
            continue
        en_val = entry.get("en", "")
        out_entry: dict[str, str] = {}
        if en_val:
            out_entry["en"] = en_val
        for code in LANG_MAP.values():
            if code == "en":
                continue
            v = entry.get(code)
            if v and v != en_val:
                out_entry[code] = v
        if out_entry:
            compact[dn] = out_entry

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(compact, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # Enrich ecosystem.json addon catalogs with 9-language labels + descriptions
    eco_path = WIKI_ROOT / "data" / "ecosystem.json"
    if eco_path.exists():
        eco = json.loads(eco_path.read_text(encoding="utf-8"))
        enriched = 0
        for addon in eco.get("addons", []):
            for item in addon.get("catalog", []):
                dn = item.get("defName", "")
                if not dn:
                    continue
                lb = compact.get(dn)
                if lb:
                    item["labels"] = lb
                    enriched += 1
                ds = descs.get(dn)
                if ds:
                    en_d = ds.get("en", item.get("description", ""))
                    d_out = {}
                    if en_d:
                        d_out["en"] = en_d
                    for code in LANG_MAP.values():
                        if code == "en":
                            continue
                        dv = ds.get(code)
                        if dv and dv != en_d:
                            d_out[code] = dv
                    if len(d_out) > 1 or ("en" in d_out and d_out["en"]):
                        item["descriptions"] = d_out
        eco_path.write_text(json.dumps(eco, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Enriched {enriched} addon catalog items in ecosystem.json with localized labels/descriptions.")

    size_kb = OUT_PATH.stat().st_size / 1024
    print(f"Wrote {OUT_PATH} ({len(compact)} defNames, {size_kb:.1f} KB)")

    # Print sanity samples
    samples = [
        "TM_Impurity_NecroticMiasma",
        "TM_Impurity_WildSurge",
        "TM_Impurity_AnimaGrace",
        "TM_Impurity_VoidHaze",
        "TM_ManaCrystal_Pure",
        "TM_ManaCrystal_Necrotic",
        "TM_ManaCrystal_Wild",
        "TM_ManaCrystal_Anima",
        "TM_ManaCrystal_Void",
        "TM_AetherNecroticChillHD",
        "TM_AetherOverloadHD",
        "TM_AetherAnimaGraceHD",
        "TM_AetherVoidDreadHD",
        "TM_AetherPump",
        "TM_AetherCrystallizer",
        "TM_MageHunters",
        "TM_DarkCoven",
        "TM_AM_AetherParasites",
        "AB_Phoenix",
    ]
    print("\n=== SANITY SAMPLES (en | ru | zh) ===")
    for s in samples:
        e = compact.get(s, {})
        print(f"  {s:30s} en={e.get('en','-')} | ru={e.get('ru','-')} | zh={e.get('zh','-')}")


if __name__ == "__main__":
    main()
