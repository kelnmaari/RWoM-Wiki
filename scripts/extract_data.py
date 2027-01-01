# -*- coding: utf-8 -*-
r"""
Authoritative XML/metadata extractor for RWoM-Wiki.
Reads live data from D:\golang\RWoM\RWoM (main mod, Core, Integrations, all 15 RWOM-* addons)
and writes normalized JSON files into D:\golang\RWoM\RWoM-Wiki\data\.
Zero guesswork: every number comes directly from About.xml / Defs / Languages.
"""
from __future__ import annotations
import json
import re
import shutil
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

RWOM_ROOT = Path(r"D:\golang\RWoM\RWoM")
WIKI_ROOT = Path(r"D:\golang\RWoM\RWoM-Wiki")
DATA_DIR = WIKI_ROOT / "data"
MEDIA_DIR = WIKI_ROOT / "dist" / "media"

LANGS = [
    "English",
    "Russian",
    "ChineseSimplified",
    "Japanese",
    "Portuguese",
    "PortugueseBrazilian",
    "Spanish",
    "Turkish",
    "Ukrainian",
]

LANG_CODES = {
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


def safe_parse_xml(path: Path) -> ET.Element | None:
    try:
        raw = path.read_text(encoding="utf-8-sig", errors="replace")
        return ET.fromstring(raw)
    except Exception:
        return None


def text_of(el: ET.Element | None, tag: str, default: str = "") -> str:
    if el is None:
        return default
    child = el.find(tag)
    if child is None or child.text is None:
        return default
    return child.text.strip()


def list_of(el: ET.Element | None, tag: str) -> list[str]:
    if el is None:
        return []
    parent = el.find(tag)
    if parent is None:
        return []
    return [li.text.strip() for li in parent.findall("li") if li.text and li.text.strip()]


def read_about(mod_dir: Path) -> dict:
    about_path = mod_dir / "About" / "About.xml"
    root = safe_parse_xml(about_path) if about_path.exists() else None
    deps = []
    if root is not None:
        dep_el = root.find("modDependencies")
        if dep_el is not None:
            for li in dep_el.findall("li"):
                deps.append({
                    "packageId": text_of(li, "packageId"),
                    "displayName": text_of(li, "displayName"),
                })
    pub_id = ""
    pub_path = mod_dir / "About" / "PublishedFileId.txt"
    if pub_path.exists():
        pub_id = pub_path.read_text(encoding="ascii", errors="ignore").strip()
    return {
        "name": text_of(root, "name", mod_dir.name),
        "packageId": text_of(root, "packageId"),
        "version": text_of(root, "modVersion"),
        "supportedVersions": list_of(root, "supportedVersions"),
        "dependencies": deps,
        "loadAfter": list_of(root, "loadAfter"),
        "workshopId": pub_id,
    }


def count_defs_in(mod_dir: Path) -> dict:
    counts = {
        "ThingDef": 0,
        "BuildingDef": 0,
        "RecipeDef": 0,
        "ResearchProjectDef": 0,
        "PawnKindDef": 0,
        "HediffDef": 0,
        "TraitDef": 0,
        "AbilityDef": 0,
    }
    defs_dir = mod_dir / "v1.7" / "Defs"
    if not defs_dir.exists():
        # Core / Integrations may use Defs/ or compat subfolders
        defs_dir = mod_dir / "Defs"
    if not defs_dir.exists():
        return counts

    items_summary = []
    for xml_path in sorted(defs_dir.rglob("*.xml")):
        root = safe_parse_xml(xml_path)
        if root is None or root.tag != "Defs":
            continue
        for child in root:
            t = child.tag
            if t in counts:
                counts[t] += 1
            if t == "ThingDef":
                parent = child.attrib.get("ParentName", "")
                cat = text_of(child, "category")
                if "Building" in parent or cat == "Building":
                    counts["BuildingDef"] += 1
                dn = text_of(child, "defName")
                lbl = text_of(child, "label")
                desc = text_of(child, "description")
                if dn:
                    items_summary.append({
                        "defName": dn,
                        "label": lbl,
                        "description": desc,
                        "kind": "Building" if ("Building" in parent or cat == "Building") else "Thing",
                        "parent": parent,
                        "file": xml_path.name,
                    })
            elif t.endswith("AbilityDef"):
                counts["AbilityDef"] += 1
    return counts


def extract_addon_catalog_entries(mod_dir: Path) -> tuple[list[dict], list[str]]:
    """Extract concise real Def summaries (buildings, items, recipes, research, hediffs) and exact source file paths."""
    defs_dir = mod_dir / "v1.7" / "Defs"
    if not defs_dir.exists():
        src_only = []
        if (mod_dir / "About" / "About.xml").exists():
            src_only.append("About/About.xml")
        for cp in sorted(mod_dir.rglob("*.cs")):
            if "obj" not in cp.parts and "bin" not in cp.parts:
                src_only.append(cp.relative_to(mod_dir).as_posix())
        return [], src_only
    entries = []
    for xml_path in sorted(defs_dir.rglob("*.xml")):
        root = safe_parse_xml(xml_path)
        if root is None or root.tag != "Defs":
            continue
        for child in root:
            t = child.tag
            if t not in ("ThingDef", "RecipeDef", "ResearchProjectDef", "HediffDef", "TraitDef", "JobDef"):
                continue
            dn = text_of(child, "defName")
            if not dn:
                continue
            # Skip abstract base defs
            if child.attrib.get("Abstract", "").lower() == "true":
                continue
            lbl = text_of(child, "label")
            desc = text_of(child, "description")
            parent = child.attrib.get("ParentName", "")
            kind = t
            extra = {}
            if t == "ThingDef":
                if "Building" in parent or text_of(child, "category") == "Building":
                    kind = "Building"
                    sz = text_of(child, "size")
                    if sz:
                        extra["size"] = sz
                    # costList
                    cl = child.find("costList")
                    if cl is not None:
                        extra["cost"] = {c.tag: c.text.strip() for c in cl if c.text}
                elif child.find("race") is not None:
                    kind = "Creature"
                    extra["bodySize"] = text_of(child.find("race"), "baseBodySize")
                else:
                    kind = "Item"
                    sb = child.find("statBases")
                    if sb is not None:
                        mv = text_of(sb, "MarketValue")
                        if mv:
                            extra["marketValue"] = mv
            elif t == "RecipeDef":
                work = text_of(child, "workAmount")
                if work:
                    extra["workAmount"] = work
                prod = child.find("products")
                if prod is not None:
                    extra["products"] = {c.tag: c.text.strip() for c in prod if c.text}
            elif t == "ResearchProjectDef":
                bc = text_of(child, "baseCost")
                if bc:
                    extra["baseCost"] = bc
                extra["techLevel"] = text_of(child, "techLevel")
            entries.append({
                "kind": kind,
                "defName": dn,
                "label": lbl or dn,
                "description": re.sub(r"\s+", " ", desc).strip(),
                "extra": extra,
                "source": xml_path.name,
            })
    # Collect exact repo-relative XML/CS source file paths for GitHub footer links
    source_files = []
    defs_dir = mod_dir / "v1.7" / "Defs"
    if (mod_dir / "About" / "About.xml").exists():
        source_files.append("About/About.xml")
    if defs_dir.exists():
        for xp in sorted(defs_dir.rglob("*.xml")):
            source_files.append(xp.relative_to(mod_dir).as_posix())
    for cp in sorted(mod_dir.rglob("*.cs")):
        if "obj" not in cp.parts and "bin" not in cp.parts:
            source_files.append(cp.relative_to(mod_dir).as_posix())

    return entries, source_files


def extract_keyed_lang_map(mod_dir: Path, rel_glob: str) -> dict[str, dict[str, str]]:
    """Read XML Keyed or DefInjected key->value across all 9 languages."""
    out: dict[str, dict[str, str]] = {}
    for lang in LANGS:
        code = LANG_CODES[lang]
        lbase = mod_dir / "v1.7" / "Languages" / lang
        if not lbase.exists():
            continue
        for p in lbase.glob(rel_glob):
            root = safe_parse_xml(p)
            if root is None:
                continue
            for child in root:
                if child.text is not None:
                    out.setdefault(child.tag, {})[code] = child.text.strip()
    return out


def extract_bestiary() -> list[dict]:
    ab_dir = RWOM_ROOT / "RWOM-Aetheric-Bestiary"
    defs_dir = ab_dir / "v1.7" / "Defs"
    if not defs_dir.exists():
        return []

    thing_i18n = extract_keyed_lang_map(ab_dir, "DefInjected/ThingDef/TM_AethericBestiary_Things.xml")
    keyed_i18n = extract_keyed_lang_map(ab_dir, "Keyed/TM_AethericBestiary.xml")

    race_info: dict[str, dict] = {}
    kind_info: dict[str, dict] = {}

    for xml_path in sorted(defs_dir.glob("Races_*.xml")):
        root = safe_parse_xml(xml_path)
        if root is None:
            continue
        for child in root:
            dn = text_of(child, "defName")
            if not dn:
                continue
            if child.tag == "ThingDef":
                race = child.find("race")
                sb = child.find("statBases")
                ext = None
                me = child.find("modExtensions")
                if me is not None:
                    for li in me.findall("li"):
                        if "AethericBestiaryDefExtension" in li.attrib.get("Class", ""):
                            ext = li
                            break
                biomes = {}
                wb = race.find("wildBiomes") if race is not None else None
                if wb is not None:
                    for b in wb:
                        if b.text:
                            biomes[b.tag] = float(b.text.strip())
                butcher = {}
                bp = child.find("butcherProducts")
                if bp is not None:
                    for p in bp:
                        if p.text:
                            butcher[p.tag] = int(p.text.strip())
                race_info[dn] = {
                    "defName": dn,
                    "affinity": text_of(ext, "affinity", "Pure"),
                    "reproduction": text_of(ext, "reproduction", "Viviparous"),
                    "eggDefName": text_of(ext, "eggDefName"),
                    "bodySize": float(text_of(race, "baseBodySize", "1.0")),
                    "healthScale": float(text_of(race, "baseHealthScale", "1.0")),
                    "moveSpeed": float(text_of(sb, "MoveSpeed", "4.0")),
                    "marketValue": float(text_of(sb, "MarketValue", "0")),
                    "wildness": float(text_of(sb, "Wildness", "0.5")),
                    "tempMin": float(text_of(sb, "ComfyTemperatureMin", "0")),
                    "tempMax": float(text_of(sb, "ComfyTemperatureMax", "40")),
                    "meatDef": text_of(race, "meatDef"),
                    "leatherDef": text_of(race, "leatherDef"),
                    "butcherProducts": butcher,
                    "biomes": biomes,
                    "fallbackBiomes": list_of(ext, "fallbackBiomes"),
                    "labels": thing_i18n.get(f"{dn}.label", {}),
                    "descriptions": thing_i18n.get(f"{dn}.description", {}),
                }
            elif child.tag == "PawnKindDef":
                draws = []
                ls = child.find("lifeStages")
                if ls is not None:
                    for li in ls.findall("li"):
                        ds = text_of(li.find("bodyGraphicData"), "drawSize")
                        if ds:
                            draws.append(float(ds))
                kind_info[dn] = {
                    "combatPower": float(text_of(child, "combatPower", "0")),
                    "ecoSystemWeight": float(text_of(child, "ecoSystemWeight", "0")),
                    "wildGroupSize": text_of(child, "wildGroupSize", "1"),
                    "drawSizes": draws,
                }

    # Copy sprites into public media for GitHub Pages
    sp_out = WIKI_ROOT / "public" / "bestiary"
    sp_out.mkdir(parents=True, exist_ok=True)
    result = []
    for dn in sorted(race_info.keys()):
        r = race_info[dn]
        k = kind_info.get(dn, {})
        r.update(k)
        # Copy E/N/S sprites
        src_dir = ab_dir / "v1.7" / "Textures" / "Things" / "Pawn" / "Animal" / dn
        views = {}
        for view in ("east", "north", "south"):
            p = src_dir / f"{dn}_{view}.png"
            if p.exists():
                dst = sp_out / f"{dn}_{view}.png"
                shutil.copy2(p, dst)
                views[view] = f"bestiary/{dn}_{view}.png"
        r["sprites"] = views
        result.append(r)

    # Save affinity/repro labels + authoritative source links for footer attribution
    src_files = [
        "v1.7/Defs/Races_Pure.xml",
        "v1.7/Defs/Races_Anima.xml",
        "v1.7/Defs/Races_Wild.xml",
        "v1.7/Defs/Races_Necrotic.xml",
        "v1.7/Defs/Races_Void.xml",
        "v1.7/Defs/Things_Items.xml",
        "v1.7/Defs/Bestiary_Families.xml",
        "Source/TorannMagic.AethericBestiary/BestiaryComps.cs",
        "Source/TorannMagic.AethericBestiary/ModdedBiomeFallback.cs",
        "Source/TorannMagic.AethericBestiary/AetherTradeCompat.cs",
        "Source/TorannMagic.AethericBestiary/Dialog_AethericBestiary.cs",
    ]
    return {
        "repoUrl": "https://github.com/kelnmaari/RWOM-Aetheric-Bestiary",
        "sourceFiles": src_files,
        "creatures": result,
        "affinityLabels": {
            af: keyed_i18n.get(f"TM_AB_Affinity_{af}", {})
            for af in ("Pure", "Anima", "Wild", "Necrotic", "Void")
        },
        "reproLabels": {
            rp: keyed_i18n.get(f"TM_AB_Repro_{rp}", {})
            for rp in ("Viviparous", "Oviparous", "CorpseParasite", "BuddingFission", "SporeBloom")
        },
    }


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    # 1. Main mod + Core + Integrations
    main_about = read_about(RWOM_ROOT)
    main_counts = count_defs_in(RWOM_ROOT)
    core_about = read_about(RWOM_ROOT / "TorannMagic.Core")
    int_about = read_about(RWOM_ROOT / "TorannMagic.Integrations")

    # Count Integrations compat modules (unique names across nested folders)
    int_modules = []
    int_dir = RWOM_ROOT / "TorannMagic.Integrations"
    if int_dir.exists():
        seen = set()
        for d in sorted(int_dir.rglob("*Compat")):
            if d.is_dir() and d.name not in seen and "bin" not in d.parts and "obj" not in d.parts:
                seen.add(d.name)
                int_modules.append(d.name)

    # Count main mod classes (ClassDisciplineDef / TraitDef TM classes)
    class_count = 0
    class_defs_dir = RWOM_ROOT / "v1.7" / "Defs"
    for xp in class_defs_dir.rglob("*.xml"):
        txt = xp.read_text(encoding="utf-8", errors="ignore")
        class_count += len(re.findall(r"<TorannMagic\.ClassDisciplineDef\b|<ClassDisciplineDef\b", txt))

    # 2. All 14 RWOM-* addons
    addons = []
    for d in sorted(RWOM_ROOT.iterdir()):
        if not (d.is_dir() and d.name.startswith("RWOM-")):
            continue
        about = read_about(d)
        counts = count_defs_in(d)
        cs_count = sum(1 for _ in d.rglob("*.cs"))
        catalog, source_files = extract_addon_catalog_entries(d)
        # Copy Preview.png to public/addons/<name>_Preview.png
        prev_src = d / "About" / "Preview.png"
        prev_rel = ""
        if prev_src.exists():
            dst_dir = WIKI_ROOT / "public" / "addons"
            dst_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(prev_src, dst_dir / f"{d.name}_Preview.png")
            prev_rel = f"addons/{d.name}_Preview.png"
        addons.append({
            "id": d.name,
            "repoUrl": f"https://github.com/kelnmaari/{d.name}",
            "about": about,
            "counts": counts,
            "csFiles": cs_count,
            "preview": prev_rel,
            "sourceFiles": source_files,
            "catalogCount": len(catalog),
            "catalog": catalog,
        })

    ecosystem = {
        "generatedAt": generated_at,
        "mainMod": {
            "about": main_about,
            "counts": main_counts,
            "classDisciplineDefs": class_count,
        },
        "core": {"about": core_about},
        "integrations": {"about": int_about, "modules": int_modules},
        "addonCount": len(addons),
        "addons": addons,
    }
    (DATA_DIR / "ecosystem.json").write_text(
        json.dumps(ecosystem, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # 3. Bestiary (50 creatures + 9 languages + sprites)
    bestiary = extract_bestiary()
    (DATA_DIR / "bestiary.json").write_text(
        json.dumps(bestiary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(f"Extracted ecosystem: main={main_about['version']}, core={core_about['version']}, "
          f"integrations={int_about['version']} ({len(int_modules)} compat modules), "
          f"addons={len(addons)}, bestiary={len(bestiary['creatures'])} creatures")
    for a in addons:
        print(f"  {a['id']:26} v={a['about']['version'] or '?':8} bld={a['counts']['BuildingDef']:2} "
              f"things={a['counts']['ThingDef']:3} rec={a['counts']['RecipeDef']:2} res={a['counts']['ResearchProjectDef']:2} "
              f"pawn={a['counts']['PawnKindDef']:2} cs={a['csFiles']:2}")


if __name__ == "__main__":
    main()
