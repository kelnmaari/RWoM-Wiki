# -*- coding: utf-8 -*-
r"""
Extracts FULL untruncated XML data from D:\golang\RWoM\RWoM\v1.7\Defs
(and any existing 9-lang DefInjected strings) for:
  - data/abilities_full.json (all TMAbilityDef)
  - data/classes_full.json (all 37 {Class} wiki entries + full TraitDef desc)
  - data/research_full.json (all ResearchProjectDef)
Zero truncation, zero invented numbers.
"""
from __future__ import annotations
import html
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

RWOM_ROOT = Path(r"D:\golang\RWoM\RWoM")
WIKI_ROOT = Path(r"D:\golang\RWoM\RWoM-Wiki")
DATA_DIR = WIKI_ROOT / "data"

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


def safe_xml(path: Path) -> ET.Element | None:
    try:
        return ET.fromstring(path.read_text(encoding="utf-8-sig", errors="replace"))
    except Exception:
        return None


def clean_text(s: str) -> str:
    if not s:
        return ""
    s = s.replace("\\n", "\n")
    s = s.replace("[PAWN_pronoun] has ", "they have ")
    s = s.replace("[PAWN_Pronoun] has ", "They have ")
    s = s.replace("[PAWN_pronoun] is ", "they are ")
    s = s.replace("[PAWN_Pronoun] is ", "They are ")
    s = s.replace("[PAWN_possessive]", "their")
    s = s.replace("[PAWN_Possessive]", "Their")
    s = s.replace("[PAWN_pronoun]", "they")
    s = s.replace("[PAWN_Pronoun]", "They")
    s = s.replace("[PAWN_objective]", "them")
    s = s.replace("[PAWN_nameDef]", "the pawn")
    s = s.replace("{PAWN_nameDef}", "the pawn")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def load_definjected_map(folder_names: tuple[str, ...]) -> tuple[dict[str, dict[str, str]], dict[str, dict[str, str]]]:
    lbls: dict[str, dict[str, str]] = {}
    descs: dict[str, dict[str, str]] = {}
    # Load root Languages/ first (classic RWoM), then v1.7/Languages/ overrides it
    lang_roots = [RWOM_ROOT / "Languages", RWOM_ROOT / "v1.7" / "Languages"]
    for lang_root in lang_roots:
        for folder, code in LANG_MAP.items():
            di = lang_root / folder / "DefInjected"
            if not di.exists():
                continue
            for fn in folder_names:
                sub = di / fn
                if not sub.exists():
                    continue
                for p in sorted(sub.glob("*.xml")):
                    root = safe_xml(p)
                    if root is None:
                        continue
                    for c in root:
                        if not c.text:
                            continue
                        t = c.tag
                        v = clean_text(c.text)
                        if not v:
                            continue
                        if t.endswith(".label"):
                            dn = t[:-6].split(".degreeDatas.", 1)[0]
                            lbls.setdefault(dn, {})[code] = v
                        elif t.endswith(".description"):
                            dn = t[:-12].split(".degreeDatas.", 1)[0]
                            descs.setdefault(dn, {})[code] = v
    return lbls, descs


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    defs_dir = RWOM_ROOT / "v1.7" / "Defs"

    ab_lbls, ab_descs = load_definjected_map(("TorannMagic.TMAbilityDef", "AbilityDef"))
    res_lbls, res_descs = load_definjected_map(("ResearchProjectDef",))
    tr_lbls, tr_descs = load_definjected_map(("TraitDef", "TorannMagic.ClassProgression.ClassDisciplineDef"))

    # 1. Abilities
    abilities: dict[str, dict] = {}
    for p in sorted(defs_dir.rglob("*.xml")):
        root = safe_xml(p)
        if root is None or root.tag != "Defs":
            continue
        for c in root:
            if not c.tag.endswith("TMAbilityDef"):
                continue
            dn = (c.findtext("defName") or "").strip()
            if not dn:
                continue
            lbl = clean_text(c.findtext("label") or "")
            dsc = clean_text(c.findtext("description") or "")
            entry = {
                "defName": dn,
                "label": lbl or dn,
                "description": dsc,
                "file": p.relative_to(RWOM_ROOT).as_posix(),
            }
            for tag in ("manaCost", "staminaCost", "chiCost", "bloodCost", "needCost", "weaponDamageFactor", "efficiencyReductionPercent", "baseCooldown", "maxTargets"):
                v = (c.findtext(tag) or "").strip()
                if v:
                    entry[tag] = v
            if dn in ab_lbls:
                entry["labels"] = ab_lbls[dn]
            if dn in ab_descs:
                entry["descriptions"] = ab_descs[dn]
            abilities[dn] = entry

    # 2. Research projects
    research: dict[str, dict] = {}
    for p in sorted(defs_dir.rglob("*.xml")):
        root = safe_xml(p)
        if root is None or root.tag != "Defs":
            continue
        for c in root:
            if c.tag != "ResearchProjectDef":
                continue
            dn = (c.findtext("defName") or "").strip()
            if not dn:
                continue
            lbl = clean_text(c.findtext("label") or "")
            dsc = clean_text(c.findtext("description") or "")
            prereqs = [li.text.strip() for li in c.findall("prerequisites/li") if li.text and li.text.strip()]
            entry = {
                "defName": dn,
                "label": lbl or dn,
                "description": dsc,
                "baseCost": (c.findtext("baseCost") or "").strip(),
                "techLevel": (c.findtext("techLevel") or "").strip(),
                "prerequisites": prereqs,
                "file": p.relative_to(RWOM_ROOT).as_posix(),
            }
            if dn in res_lbls:
                entry["labels"] = res_lbls[dn]
            if dn in res_descs:
                entry["descriptions"] = res_descs[dn]
            research[dn] = entry

    # 3. TraitDef full descriptions
    trait_descs: dict[str, str] = {}
    trait_labels: dict[str, str] = {}
    for p in sorted(defs_dir.rglob("*.xml")):
        root = safe_xml(p)
        if root is None or root.tag != "Defs":
            continue
        for c in root:
            if c.tag != "TraitDef":
                continue
            dn = (c.findtext("defName") or "").strip()
            if not dn:
                continue
            deg = c.find("degreeDatas/li")
            if deg is not None:
                lbl = clean_text(deg.findtext("label") or "")
                dsc = clean_text(deg.findtext("description") or "")
                if lbl:
                    trait_labels[dn] = lbl
                if dsc:
                    trait_descs[dn] = dsc

    # 4. Extract all 37 {Class} pages from wiki/RWoM/Classes
    classes: dict[str, dict] = {}
    cls_root = WIKI_ROOT / "wiki" / "RWoM" / "Classes"
    for p in sorted(cls_root.rglob("*.md")):
        txt = p.read_text(encoding="utf-8", errors="replace")
        if "{{Class" not in txt:
            continue
        pid = p.relative_to(WIKI_ROOT / "wiki").with_suffix("").as_posix()
        def grab(k):
            m = re.search(rf"\|{k}\s*=\s*(.+)", txt)
            return html.unescape(m.group(1).strip()) if m else ""
        trait = grab("trait")
        name = grab("name") or p.stem.replace("_", " ")
        m_img = re.search(r"\[\[File:([^\]|]+)", grab("image"), re.I)
        m_desc = re.search(r"\}\}\s*\n\s*'''[^']+'''\s*[—–-]\s*(.+)", txt)
        desc = trait_descs.get(trait) or (clean_text(m_desc.group(1)) if m_desc else "")
        # Stat modifiers
        stats = []
        m_st = re.search(r"==Stat Modifiers==\s*(.+?)(?:\n==|\Z)", txt, re.S)
        if m_st:
            for ln in m_st.group(1).splitlines():
                sm = re.match(r"^\*\s*([^:]+):\s*(.+)$", ln.strip())
                if sm:
                    stats.append({"stat": sm.group(1).strip(), "val": sm.group(2).strip()})
        # Progression note
        prog_note = ""
        m_pn = re.search(r"==Progression &amp; Notes==\s*(.+?)(?:\n==|\Z)", txt, re.S)
        if m_pn:
            prog_note = clean_text(m_pn.group(1))
        # Detailed ability rows
        ab_rows = []
        m_ab = re.search(r"==Detailed Abilities Reference.*?==\s*\{\|(.*?)\|\}", txt, re.S)
        if m_ab:
            for block in m_ab.group(1).split("|-")[1:]:
                cols = [c.strip() for c in block.strip().lstrip("|").split("||")]
                if len(cols) >= 8:
                    im = re.search(r"\[\[File:([^\]|]+)", cols[0], re.I)
                    cm = re.search(r"<code>([^<]+)</code>", cols[2], re.I)
                    dn = cm.group(1).strip() if cm else ""
                    lbl_plain = re.sub(r"'''|''", "", cols[1]).strip()
                    full_ab = abilities.get(dn, {})
                    ab_rows.append({
                        "icon": im.group(1).strip() if im else "",
                        "defName": dn,
                        "label": full_ab.get("label") or lbl_plain,
                        "cost": cols[3],
                        "cd": cols[4],
                        "range": cols[5],
                        "warmup": cols[6],
                        "description": full_ab.get("description") or clean_text(re.sub(r"<br\s*/?>", "\n", cols[7])),
                    })
        disc_dn = "TM_Discipline" + trait[3:] if trait.startswith("TM_") else f"TM_Discipline{trait}"
        classes[pid] = {
            "id": pid,
            "stem": p.stem,
            "name": name,
            "image": m_img.group(1).strip() if m_img else "",
            "type": grab("type"),
            "role": grab("role"),
            "resource": grab("resource"),
            "trait": trait,
            "abilitiesCount": grab("abilities"),
            "progression": grab("progression"),
            "description": desc,
            "stats": stats,
            "progressionNote": prog_note,
            "abilities": ab_rows,
            "labels": tr_lbls.get(disc_dn) or tr_lbls.get(trait) or {},
        }

    # Count distinct normalized ability descriptions (ignoring numbers/rank headers)
    base_descs = {}
    for dn, ab in abilities.items():
        base_dn = re.sub(r"_(?:I|II|III|IV|V)$", "", dn)
        if base_dn not in base_descs:
            base_descs[base_dn] = {"label": ab["label"], "description": ab["description"]}

    (DATA_DIR / "abilities_full.json").write_text(json.dumps(abilities, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "classes_full.json").write_text(json.dumps(classes, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "research_full.json").write_text(json.dumps(research, ensure_ascii=False, indent=2), encoding="utf-8")

    # Export compact base list for translation subagents
    packs_dir = DATA_DIR / "i18n_packs" / "src"
    packs_dir.mkdir(parents=True, exist_ok=True)
    (packs_dir / "abilities_base.json").write_text(json.dumps(base_descs, ensure_ascii=False, indent=2), encoding="utf-8")
    (packs_dir / "classes_src.json").write_text(json.dumps({
        pid: {"name": c["name"], "description": c["description"], "progressionNote": c["progressionNote"]}
        for pid, c in classes.items()
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    (packs_dir / "research_src.json").write_text(json.dumps({
        dn: {"label": r["label"], "description": r["description"]}
        for dn, r in research.items()
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    # Split base abilities into 4 chunks for parallel translation
    items = list(base_descs.items())
    chunk_sz = (len(items) + 3) // 4
    for i in range(4):
        chunk = dict(items[i * chunk_sz:(i + 1) * chunk_sz])
        (packs_dir / f"abilities_chunk_{i+1}.json").write_text(json.dumps(chunk, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Abilities: {len(abilities)} total, {len(base_descs)} base families (4 chunks of ~{chunk_sz})")
    print(f"Classes:   {len(classes)} (untruncated XML descriptions attached)")
    print(f"Research:  {len(research)} (untruncated XML descriptions attached)")
    print(f"Death Knight Shroud full len: {len(abilities.get('TM_ShroudOfDarkness', {}).get('description', ''))} chars")
    print(f"Apothecary Bliss full len:    {len(abilities.get('TM_HerbalBliss', {}).get('description', ''))} chars")


if __name__ == "__main__":
    main()
