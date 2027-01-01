# -*- coding: utf-8 -*-
r"""
Extracts authoritative class progression, books, trials, career abilities,
and detailed ability upgrade stats directly from D:\golang\RWoM\RWoM\v1.7\Defs.
Writes data/class_progression_full.json.
"""
from __future__ import annotations
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

RWOM_ROOT = Path(r"D:\golang\RWoM\RWoM")
WIKI_ROOT = Path(r"D:\golang\RWoM\RWoM-Wiki")
DEFS_DIR = RWOM_ROOT / "v1.7" / "Defs"
OUT_PATH = WIKI_ROOT / "data" / "class_progression_full.json"


def safe_xml(path: Path) -> ET.Element | None:
    try:
        return ET.fromstring(path.read_text(encoding="utf-8-sig", errors="replace"))
    except Exception:
        return None


def text(el: ET.Element | None, path: str, default: str = "") -> str:
    if el is None:
        return default
    c = el.find(path)
    return (c.text or "").strip() if c is not None and c.text else default


def main():
    # 1. Extract all ClassDisciplineDef entries from CustomDefs/
    disciplines_by_trait: dict[str, dict] = {}
    disciplines_list: list[dict] = []
    for p in sorted((DEFS_DIR / "CustomDefs").glob("*.xml")):
        rt = safe_xml(p)
        if rt is None:
            continue
        for c in rt:
            if not c.tag.endswith("ClassDisciplineDef"):
                continue
            dn = text(c, "defName")
            legacy = text(c, "legacyTrait")
            spells = []
            sp_el = c.find("spells")
            if sp_el is not None:
                for li in sp_el.findall("li"):
                    ab = text(li, "ability")
                    st = text(li, "stage")
                    if ab:
                        spells.append({"ability": ab, "stage": st})
            rec = {
                "defName": dn,
                "label": text(c, "label"),
                "profileId": text(c, "profileId"),
                "domain": text(c, "domain"),
                "legacyTrait": legacy,
                "foundationBook": text(c, "foundationBook"),
                "adeptBook": text(c, "adeptBook"),
                "adeptTrialId": text(c, "adeptTrialId"),
                "masterBook": text(c, "masterBook"),
                "masterTrialId": text(c, "masterTrialId"),
                "spells": spells,
                "file": p.relative_to(RWOM_ROOT).as_posix(),
            }
            disciplines_list.append(rec)
            if legacy:
                disciplines_by_trait[legacy] = rec

    # 2. Extract detailed ability stats + career/progression abilities
    ability_meta: dict[str, dict] = {}
    progression_files = (
        "Abilities_ApothecaryCareer.xml",
        "Abilities_CommanderCareer.xml",
        "Abilities_FacelessCareer.xml",
        "Abilities_MonkCareer.xml",
        "Abilities_PsionicCareer.xml",
        "Abilities_BladePassage.xml",
        "Abilities_BladeSevenSteps.xml",
        "Abilities_GladiatorProgression.xml",
        "Abilities_RangerBreakthrough.xml",
        "Abilities_RangerSafeTrail.xml",
        "Abilities_SniperArmorFracture.xml",
        "Abilities_SniperProgression.xml",
        "Abilities_SniperSingleOpening.xml",
        "Abilities_SpiritAspects.xml",
    )
    career_abilities: dict[str, list[dict]] = {}

    for p in sorted((DEFS_DIR / "AbilityDefs").glob("*.xml")):
        if p.name.startswith("Bridge_"):
            continue
        rt = safe_xml(p)
        if rt is None or rt.tag != "Defs":
            continue
        is_prog = p.name in progression_files
        for c in rt:
            if not c.tag.endswith("TMAbilityDef"):
                continue
            dn = text(c, "defName")
            if not dn:
                continue
            info: dict = {
                "defName": dn,
                "label": text(c, "label", dn),
                "description": re.sub(r"\s+", " ", (text(c, "description") or "").replace("\\n", " ")).strip(),
                "file": p.name,
                "isProgression": is_prog,
            }
            for tag in (
                "manaCost", "staminaCost", "chiCost", "bloodCost", "needCost",
                "baseCooldown", "maxLevel", "efficiencyReductionPercent",
                "powerReductionPercent", "versatilityReductionPercent",
                "weaponDamageFactor", "canCopy", "learnCost", "requiredLevel",
                "isSustained", "shouldInitialize", "warmupTime", "range",
                "effectRadius", "maxTargets", "targetCount",
            ):
                v = text(c, tag)
                if v:
                    info[tag] = v
            main_verb = c.find("MainVerb")
            if main_verb is not None:
                rng = text(main_verb, "range")
                wt = text(main_verb, "warmupTime")
                cd = text(main_verb, "SecondsBetweenShots")
                rad = text(main_verb, "TargetAoEProperties/range")
                if rng and "range" not in info:
                    info["range"] = rng
                if wt and "warmupTime" not in info:
                    info["warmupTime"] = wt
                if cd and "baseCooldown" not in info:
                    info["baseCooldown"] = cd
                if rad and "effectRadius" not in info:
                    info["effectRadius"] = rad
            ability_meta[dn] = info
            if is_prog:
                career_abilities.setdefault(p.name, []).append(info)

    # 3. Extract Book / Torn Book / Master Tome links
    books_by_name: dict[str, dict] = {}
    for p in sorted(DEFS_DIR.rglob("*.xml")):
        if "Language" in p.parts:
            continue
        rt = safe_xml(p)
        if rt is None or rt.tag != "Defs":
            continue
        for c in rt:
            if c.tag != "ThingDef":
                continue
            dn = text(c, "defName")
            if not dn:
                continue
            if dn.startswith(("BookOf", "Torn_BookOf", "TM_MasterTome", "TM_SuperSoldierFieldManual")):
                books_by_name[dn] = {
                    "defName": dn,
                    "label": text(c, "label", dn),
                    "description": re.sub(r"\s+", " ", text(c, "description")).strip(),
                    "file": p.relative_to(RWOM_ROOT).as_posix(),
                }

    # 4. Extract JobDefs & HediffDefs for careers
    career_jobs: dict[str, list[dict]] = {}
    for p in sorted((DEFS_DIR / "JobDefs").glob("TM_*Career.xml")):
        rt = safe_xml(p)
        if rt is None:
            continue
        lst = []
        for c in rt:
            if c.tag == "JobDef":
                dn = text(c, "defName")
                rs = text(c, "reportString")
                if dn:
                    lst.append({"defName": dn, "reportString": rs})
        if lst:
            career_jobs[p.stem] = lst

    # 5. Map career/progression files -> class trait
    career_map = {
        "TM_Apothecary": ["Abilities_ApothecaryCareer.xml"],
        "TM_Commander": ["Abilities_CommanderCareer.xml"],
        "Faceless": ["Abilities_FacelessCareer.xml"],
        "TM_Monk": ["Abilities_MonkCareer.xml"],
        "TM_Psionic": ["Abilities_PsionicCareer.xml"],
        "Bladedancer": ["Abilities_BladePassage.xml", "Abilities_BladeSevenSteps.xml"],
        "Gladiator": ["Abilities_GladiatorProgression.xml"],
        "Ranger": ["Abilities_RangerBreakthrough.xml", "Abilities_RangerSafeTrail.xml"],
        "TM_Sniper": ["Abilities_SniperArmorFracture.xml", "Abilities_SniperProgression.xml", "Abilities_SniperSingleOpening.xml"],
        "TM_Shaman": ["Abilities_SpiritAspects.xml"],
    }

    # 6. Also scan MagicPower / MightPower defs or C# upgrade keys if present
    # Extract exact upgrade labels from AbilityDefs/Keyed
    magic_upgrade_count = sum(1 for a in ability_meta.values() if a.get("manaCost"))
    might_upgrade_count = sum(1 for a in ability_meta.values() if a.get("staminaCost") or a.get("chiCost"))

    out = {
        "disciplinesByTrait": disciplines_by_trait,
        "disciplinesList": disciplines_list,
        "careerMap": career_map,
        "careerAbilities": career_abilities,
        "careerJobs": career_jobs,
        "books": books_by_name,
        "abilityMeta": ability_meta,
        "stats": {
            "disciplines": len(disciplines_list),
            "abilities": len(ability_meta),
            "magicAbilities": magic_upgrade_count,
            "mightAbilities": might_upgrade_count,
            "progressionAbilityFiles": len(career_abilities),
            "books": len(books_by_name),
        },
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUT_PATH}: {out['stats']}")


if __name__ == "__main__":
    main()
