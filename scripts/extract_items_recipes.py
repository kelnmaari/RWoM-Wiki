# -*- coding: utf-8 -*-
r"""
Extracts FULL visual item/building/weapon/apparel/recipe database + real mod PNG icons
for RWoM-Wiki across main RWoM (incl. Royalty/Ideology/Biotech/Anomaly/Odyssey) and all 14 RWOM-* addons.

Outputs:
  - public/icons/<name>.png          (real in-game PNG thumbnails, deduplicated)
  - data/items_db.json               (compact metadata + stats + craftedBy + usedIn + icon paths)
  - data/item_descs/<lang>.json      (per-language descriptions loaded lazily for zero bloat)
  - updates data/ecosystem.json      (adds 9-lang summaries, sub-pages, and Workshop URLs to all 14 addons)
"""
from __future__ import annotations
import hashlib
import json
import re
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

RWOM_ROOT = Path(r"D:\golang\RWoM\RWoM")
WIKI_ROOT = Path(r"D:\golang\RWoM\RWoM-Wiki")
DATA_DIR = WIKI_ROOT / "data"
ICONS_DIR = WIKI_ROOT / "public" / "icons"
ITEM_DESCS_DIR = DATA_DIR / "item_descs"

ALL_LANGS = ["en", "ru", "zh", "ja", "pt", "pt-BR", "es", "tr", "uk"]
SKIP_CATS = {"Mote", "Projectile", "Filth", "Gas", "Ethereal", "PsychicDrone"}
SKIP_PATTERNS = re.compile(
    r"^(Mote_|TM_Mote_|Bullet_|TM_Bullet_|Projectile_|TM_Proj_|TM_Projectile_|TM_AC_Proj_|TM_Arrow_|TM_Bolt_|"
    r"Filth_|Skyfaller_|TM_AC_ShipPartIncoming|FlyingObject_|Buff_|Laser_|MovingObject$|"
    r"TM_SphereBolt_|TM_PistolSpec_Base\d+|TM_RifleSpec_Base\d+|TM_ShotgunSpec_Base\d+|TM_TechnoWeapon_Base\d+|"
    r"TM_TechnoTurret_Base_RL|Gun_Mark-IV_RL|TM_ActiveLightPod$|TM_Meteorite(?:_I|_II|_III)?$|"
    r"TM_ItemFireballProjectile$|TM_ItemLightningProjectile$|TM_Faceless_Projectile$|TM_Psionic_Projectile$|"
    r"TM_EA_FrostShardProjectile$|TM_RangerHuntArrow$|TM_SidearmOrbBolt$|TM_Sniper(?:Aimed|Fracture|Opening)Round$|"
    r"TM_Gladiator_(?:Fortitude|Sprint)$|TM_Paladin_(?:Heal|Overwhelm|Shield)$|TM_SummonedPawn$|"
    r"TM_GravshipManaBolt$|TM_Unfinished|Unfinished)|"
    r"(_Proj_|Proj_|Projectile|ShipPartIncoming|IncomingPod)$",
    re.I,
)


def safe_xml(path: Path) -> ET.Element | None:
    try:
        return ET.fromstring(path.read_text(encoding="utf-8-sig", errors="replace"))
    except Exception:
        return None


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").replace("\\n", " ")).strip()


def merge_el_text(node: ET.Element | None, path: str) -> str:
    if node is None:
        return ""
    el = node.find(path)
    return el.text.strip() if el is not None and el.text else ""


def index_textures(mod_dir: Path) -> dict[str, Path]:
    """Map normalized relative texture path (no extension, forward slashes, lower) -> PNG Path."""
    out: dict[str, Path] = {}
    tex_roots = []
    for cand in (mod_dir / "v1.7" / "Textures", mod_dir / "Textures"):
        if cand.exists():
            tex_roots.append(cand)
    # DLC textures inside v1.7/<DLC>/Textures
    v17 = mod_dir / "v1.7"
    if v17.exists():
        for dlc in ("Royalty", "Ideology", "Biotech", "Anomaly", "Odyssey"):
            dt = v17 / dlc / "Textures"
            if dt.exists():
                tex_roots.append(dt)
    for tr in tex_roots:
        for png in sorted(tr.rglob("*.png")):
            rel = png.relative_to(tr).with_suffix("").as_posix().lower()
            out.setdefault(rel, png)
            # Also store stripped directional / stack suffixes for easy fallback
            base_rel = re.sub(r"_(south|north|east|west|side|menuicon|a|b|c|d|e)$", "", rel)
            out.setdefault(f"__base__:{base_rel}", png)
            folder = png.parent.relative_to(tr).as_posix().lower()
            out.setdefault(f"__dir__:{folder}", png)
    return out


def resolve_tex(tex_path: str, tex_idx: dict[str, Path], fallback_idx: dict[str, Path]) -> Path | None:
    if not tex_path:
        return None
    norm = tex_path.replace("\\", "/").strip().lstrip("/").lower()
    if norm.endswith(".png"):
        norm = norm[:-4]
    for idx in (tex_idx, fallback_idx):
        for cand in (
            norm,
            f"{norm}_south",
            f"{norm}_east",
            f"{norm}_a",
            f"{norm}_menuicon",
            f"{norm}_side",
            f"__base__:{norm}",
            f"__dir__:{norm}",
        ):
            if cand in idx:
                return idx[cand]
    return None


def classify_thing(el: ET.Element, parent_chain: list[str], merged_tags: dict) -> str:
    joined_p = " ".join(parent_chain).lower()
    cat = merged_tags.get("category", "")
    if el.find("race") is not None or merged_tags.get("hasRace"):
        return "Creature"
    if el.find("plant") is not None or cat == "Plant" or "plant" in joined_p:
        return "Plant"
    if cat == "Building" or "building" in joined_p or merged_tags.get("isBuilding"):
        return "Building"
    if "scroll" in joined_p or "book" in joined_p or "tome" in joined_p or merged_tags.get("defName", "").startswith(("SpellOf_", "BookOf_")):
        return "Scroll"
    if "weapon" in joined_p or el.find("weaponTags") is not None or merged_tags.get("hasWeapon"):
        return "Weapon"
    if "apparel" in joined_p or el.find("apparel") is not None or merged_tags.get("hasApparel"):
        return "Apparel"
    if "bodypart" in joined_p or "prosthetic" in joined_p or "bionic" in joined_p or "implant" in joined_p or "archotech" in joined_p:
        return "Prosthetic"
    if el.find("ingestible") is not None or merged_tags.get("isDrug"):
        return "Consumable"
    if el.find("stuffProps") is not None or "resource" in joined_p or merged_tags.get("isStuff"):
        return "Material"
    if "gem" in joined_p or "crystal" in joined_p or "artifact" in joined_p:
        return "Artifact"
    return "Item"


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    ICONS_DIR.mkdir(parents=True, exist_ok=True)
    ITEM_DESCS_DIR.mkdir(parents=True, exist_ok=True)

    labels = json.loads((DATA_DIR / "labels.json").read_text(encoding="utf-8")) if (DATA_DIR / "labels.json").exists() else {}
    descs = json.loads((DATA_DIR / "descriptions.json").read_text(encoding="utf-8")) if (DATA_DIR / "descriptions.json").exists() else {}

    mods: list[tuple[str, Path, str]] = [("RWoM", RWOM_ROOT, "https://github.com/kelnmaari/RWoM")]
    for d in sorted(RWOM_ROOT.iterdir()):
        if d.is_dir() and d.name.startswith("RWOM-"):
            mods.append((d.name, d, f"https://github.com/kelnmaari/{d.name}"))

    # 1. Index all PNG textures
    tex_by_mod: dict[str, dict[str, Path]] = {}
    for mid, mdir, _ in mods:
        tex_by_mod[mid] = index_textures(mdir)
    main_tex = tex_by_mod["RWoM"]

    # 2. Collect ALL ThingDefs (abstract + concrete) and RecipeDefs across all mods
    named_defs: dict[str, dict] = {}
    concrete_things: dict[str, dict] = {}
    recipes: list[dict] = []

    def gather_defs_dirs(mdir: Path) -> list[Path]:
        dirs = []
        v17 = mdir / "v1.7"
        if (v17 / "Defs").exists():
            dirs.append(v17 / "Defs")
        if v17.exists():
            for dlc in ("Royalty", "Ideology", "Biotech", "Anomaly", "Odyssey"):
                dd = v17 / dlc / "Defs"
                if dd.exists():
                    dirs.append(dd)
        if not dirs and (mdir / "Defs").exists():
            dirs.append(mdir / "Defs")
        return dirs

    def extract_dict_children(parent: ET.Element | None) -> dict[str, int | float | str]:
        if parent is None:
            return {}
        out = {}
        for ch in parent:
            if ch.text and ch.text.strip():
                txt = ch.text.strip()
                try:
                    out[ch.tag] = int(txt)
                except ValueError:
                    try:
                        out[ch.tag] = float(txt)
                    except ValueError:
                        out[ch.tag] = txt
        return out

    def extract_li_text(node: ET.Element | None) -> list[str]:
        if node is None:
            return []
        return [li.text.strip() for li in node.findall("li") if li.text and li.text.strip()]

    for mid, mdir, repo_url in mods:
        for ddir in gather_defs_dirs(mdir):
            for xp in sorted(ddir.rglob("*.xml")):
                root = safe_xml(xp)
                if root is None or root.tag != "Defs":
                    continue
                rel_file = xp.relative_to(mdir).as_posix()
                for c in root:
                    if c.tag == "ThingDef":
                        name_attr = c.attrib.get("Name", "")
                        parent_attr = c.attrib.get("ParentName", "")
                        dn = (c.findtext("defName") or "").strip()
                        is_abs = c.attrib.get("Abstract", "").lower() == "true"
                        gd = c.find("graphicData")
                        ui_icon = (c.findtext("uiIconPath") or "").strip()
                        tex_path = (gd.findtext("texPath") if gd is not None else "") or ""
                        sb = extract_dict_children(c.find("statBases"))
                        cost_list = extract_dict_children(c.find("costList"))
                        cost_stuff = merge_el_text(c, "costStuffCount")
                        stuff_cats = extract_li_text(c.find("stuffCategories"))
                        res_pre = merge_el_text(c, "researchPrerequisite")
                        res_pres = extract_li_text(c.find("researchPrerequisites"))
                        if res_pre and res_pre not in res_pres:
                            res_pres.insert(0, res_pre)
                        rec_maker = c.find("recipeMaker")
                        maker_info = None
                        if rec_maker is not None:
                            rm_users = extract_li_text(rec_maker.find("recipeUsers"))
                            rm_res = merge_el_text(rec_maker, "researchPrerequisite")
                            rm_res_list = extract_li_text(rec_maker.find("researchPrerequisites"))
                            if rm_res and rm_res not in rm_res_list:
                                rm_res_list.insert(0, rm_res)
                            rm_skill = {}
                            sr = rec_maker.find("skillRequirements")
                            if sr is not None:
                                rm_skill = extract_dict_children(sr)
                            maker_info = {
                                "workbenches": rm_users,
                                "research": rm_res_list,
                                "skill": rm_skill,
                            }
                        pc = c.find("comps")
                        power = None
                        if pc is not None:
                            for li in pc.findall("li"):
                                cls = li.attrib.get("Class", "")
                                if "CompProperties_Power" in cls:
                                    bpc = li.findtext("basePowerConsumption")
                                    if bpc:
                                        power = bpc.strip()
                        # Weapon damage quick extract
                        ranged_dmg = None
                        verbs = c.find("verbs")
                        if verbs is not None:
                            for li in verbs.findall("li"):
                                rng = li.findtext("range")
                                if rng:
                                    ranged_dmg = ranged_dmg or {}
                                    ranged_dmg["range"] = rng.strip()
                        tools = c.find("tools")
                        melee_pwr = None
                        if tools is not None:
                            pwrs = []
                            for li in tools.findall("li"):
                                pw = li.findtext("power")
                                if pw:
                                    try: pwrs.append(float(pw.strip()))
                                    except ValueError: pass
                            if pwrs:
                                melee_pwr = max(pwrs)

                        raw_obj = {
                            "el": c,
                            "mod": mid,
                            "repoUrl": repo_url,
                            "file": rel_file,
                            "parent": parent_attr,
                            "defName": dn,
                            "label": clean(c.findtext("label") or ""),
                            "description": clean(c.findtext("description") or ""),
                            "category": merge_el_text(c, "category"),
                            "texPath": ui_icon or tex_path.strip(),
                            "graphicTex": tex_path.strip(),
                            "uiIcon": ui_icon,
                            "size": merge_el_text(c, "size"),
                            "statBases": sb,
                            "costList": cost_list,
                            "costStuffCount": cost_stuff,
                            "stuffCategories": stuff_cats,
                            "research": res_pres,
                            "recipeMaker": maker_info,
                            "power": power,
                            "hasRace": c.find("race") is not None,
                            "hasWeapon": c.find("weaponTags") is not None,
                            "hasApparel": c.find("apparel") is not None,
                            "isDrug": (c.find("ingestible") is not None and (c.findtext("ingestible/drugCategory") or "").strip() != ""),
                            "isStuff": c.find("stuffProps") is not None,
                            "isBuilding": merge_el_text(c, "category") == "Building",
                            "ranged": ranged_dmg,
                            "meleePower": melee_pwr,
                            "isAbstract": is_abs,
                            "butcherProducts": extract_dict_children(c.find("butcherProducts")),
                            "meatDef": merge_el_text(c, "race/meatDef"),
                            "leatherDef": merge_el_text(c, "race/leatherDef"),
                        }
                        if name_attr:
                            named_defs[name_attr] = raw_obj
                        if dn and not is_abs:
                            concrete_things[dn] = raw_obj

                    elif c.tag == "RecipeDef":
                        dn = (c.findtext("defName") or "").strip()
                        if not dn or c.attrib.get("Abstract", "").lower() == "true":
                            continue
                        ings = []
                        ing_el = c.find("ingredients")
                        if ing_el is not None:
                            for li in ing_el.findall("li"):
                                cnt = li.findtext("count")
                                try:
                                    cnt_v = int(float(cnt)) if cnt and float(cnt).is_integer() else float(cnt) if cnt else 1
                                except ValueError:
                                    cnt_v = 1
                                tdefs = extract_li_text(li.find("filter/thingDefs"))
                                cats = extract_li_text(li.find("filter/categories"))
                                if tdefs:
                                    ings.append({"defs": tdefs, "count": cnt_v})
                                elif cats:
                                    ings.append({"cats": cats, "count": cnt_v})
                        prods = extract_dict_children(c.find("products"))
                        users = extract_li_text(c.find("recipeUsers"))
                        res_p = merge_el_text(c, "researchPrerequisite")
                        res_ps = extract_li_text(c.find("researchPrerequisites"))
                        if res_p and res_p not in res_ps:
                            res_ps.insert(0, res_p)
                        sr = extract_dict_children(c.find("skillRequirements"))
                        work_amt = merge_el_text(c, "workAmount")
                        recipes.append({
                            "defName": dn,
                            "mod": mid,
                            "file": rel_file,
                            "label": clean(c.findtext("label") or ""),
                            "workAmount": work_amt,
                            "ingredients": ings,
                            "products": prods,
                            "workbenches": users,
                            "research": res_ps,
                            "skill": sr,
                        })

    # Helper: resolve simple ParentName inheritance
    def resolve_inherited(obj: dict) -> tuple[dict, list[str]]:
        chain = []
        p_name = obj["parent"]
        seen = set()
        merged = dict(obj)
        merged["statBases"] = dict(obj["statBases"])
        merged["research"] = list(obj["research"])
        merged["recipeMaker"] = dict(obj["recipeMaker"]) if obj["recipeMaker"] else None
        while p_name and p_name not in seen:
            seen.add(p_name)
            chain.append(p_name)
            par = named_defs.get(p_name)
            if not par:
                break
            for k in ("texPath", "graphicTex", "uiIcon", "category", "size", "power", "costStuffCount"):
                if not merged.get(k) and par.get(k):
                    merged[k] = par[k]
            if not merged["costList"] and par["costList"]:
                merged["costList"] = dict(par["costList"])
            if not merged["stuffCategories"] and par["stuffCategories"]:
                merged["stuffCategories"] = list(par["stuffCategories"])
            for k in ("hasRace", "hasWeapon", "hasApparel", "isDrug", "isStuff", "isBuilding"):
                merged[k] = merged[k] or par[k]
            for sk, sv in par["statBases"].items():
                merged["statBases"].setdefault(sk, sv)
            if not merged["research"] and par["research"]:
                merged["research"] = list(par["research"])
            if par["recipeMaker"]:
                if not merged["recipeMaker"]:
                    merged["recipeMaker"] = dict(par["recipeMaker"])
                else:
                    if not merged["recipeMaker"]["workbenches"] and par["recipeMaker"]["workbenches"]:
                        merged["recipeMaker"]["workbenches"] = list(par["recipeMaker"]["workbenches"])
                    if not merged["recipeMaker"]["research"] and par["recipeMaker"]["research"]:
                        merged["recipeMaker"]["research"] = list(par["recipeMaker"]["research"])
            p_name = par["parent"]
        return merged, chain

    # Copy unique icons once
    copied_by_src: dict[Path, str] = {}
    def get_icon_url(src: Path | None) -> str:
        if not src or not src.exists():
            return ""
        if src in copied_by_src:
            return copied_by_src[src]
        h = hashlib.md5(str(src).encode("utf-8")).hexdigest()[:6]
        safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", src.stem)[:40]
        fname = f"{safe}_{h}.png"
        dst = ICONS_DIR / fname
        if not dst.exists() or dst.stat().st_size != src.stat().st_size:
            shutil.copy2(src, dst)
        rel = f"icons/{fname}"
        copied_by_src[src] = rel
        return rel

    # Build final items dict
    items: dict[str, dict] = {}
    for dn, raw_obj in sorted(concrete_things.items()):
        if SKIP_PATTERNS.match(dn):
            continue
        merged, chain = resolve_inherited(raw_obj)
        if merged["category"] in SKIP_CATS:
            continue
        kind = classify_thing(raw_obj["el"], chain, merged)

        # Resolve best icon
        mod_tex = tex_by_mod.get(merged["mod"], main_tex)
        src_png = (
            resolve_tex(merged["uiIcon"], mod_tex, main_tex)
            or resolve_tex(merged["graphicTex"], mod_tex, main_tex)
            or resolve_tex(merged["texPath"], mod_tex, main_tex)
        )
        # Fallback for Bestiary creatures: reuse bestiary/<dn>_east.png
        icon_rel = get_icon_url(src_png)
        if not icon_rel and merged["mod"] == "RWOM-Aetheric-Bestiary":
            cand = WIKI_ROOT / "public" / "bestiary" / f"{dn}_east.png"
            if cand.exists():
                icon_rel = f"bestiary/{dn}_east.png"

        # Clean stats dict
        sb = merged["statBases"]
        stats = {}
        for sk in ("MarketValue", "Mass", "MaxHitPoints", "WorkToMake", "WorkToBuild", "ArmorRating_Sharp", "ArmorRating_Blunt", "Beauty", "Cleanliness", "MedicalPotency", "Nutrition", "Flammability"):
            if sk in sb:
                stats[sk] = sb[sk]
        if merged.get("size"):
            stats["Size"] = merged["size"]
        if merged.get("power"):
            stats["Power"] = merged["power"]
        if merged.get("meleePower"):
            stats["MeleePower"] = merged["meleePower"]
        if merged.get("ranged") and merged["ranged"].get("range"):
            stats["Range"] = merged["ranged"]["range"]

        # Synthesize craftedBy from recipeMaker / building costList
        crafted_by = []
        if kind == "Building" and (merged["costList"] or merged["costStuffCount"]):
            ings = [{"defs": [k], "count": v} for k, v in merged["costList"].items()]
            if merged["costStuffCount"]:
                ings.append({"cats": merged["stuffCategories"] or ["Stuff"], "count": merged["costStuffCount"]})
            crafted_by.append({
                "recipe": f"Build:{dn}",
                "kind": "build",
                "workbenches": [],
                "ingredients": ings,
                "products": {dn: 1},
                "workAmount": stats.get("WorkToBuild", ""),
                "research": merged["research"],
            })
        elif merged["recipeMaker"] and merged["recipeMaker"]["workbenches"] and (merged["costList"] or merged["costStuffCount"]):
            ings = [{"defs": [k], "count": v} for k, v in merged["costList"].items()]
            if merged["costStuffCount"]:
                ings.append({"cats": merged["stuffCategories"] or ["Stuff"], "count": merged["costStuffCount"]})
            crafted_by.append({
                "recipe": f"Make:{dn}",
                "kind": "craft",
                "workbenches": merged["recipeMaker"]["workbenches"],
                "ingredients": ings,
                "products": {dn: 1},
                "workAmount": stats.get("WorkToMake", ""),
                "research": merged["recipeMaker"]["research"] or merged["research"],
                "skill": merged["recipeMaker"].get("skill") or {},
            })

        items[dn] = {
            "d": dn,
            "m": merged["mod"],
            "r": merged["repoUrl"],
            "f": merged["file"],
            "k": kind,
            "i": icon_rel,
            "l": merged["label"] or dn,
            "st": stats,
            "res": merged["research"],
            "cb": crafted_by,
            "ui": [],
        }
        # For Creatures, record butcherProducts / meat / leather as reverse drops
        if kind == "Creature":
            drops = {}
            if merged.get("meatDef"): drops[merged["meatDef"]] = "meat"
            if merged.get("leatherDef"): drops[merged["leatherDef"]] = "leather"
            for bk, bv in (merged.get("butcherProducts") or {}).items():
                drops[bk] = bv
            if drops:
                items[dn]["dr"] = drops

    # 3. Attach ALL explicit RecipeDefs to both craftedBy (products) and usedIn (ingredients)
    for rec in recipes:
        rec_obj = {
            "recipe": rec["defName"],
            "kind": "recipe",
            "mod": rec["mod"],
            "label": rec["label"],
            "workbenches": rec["workbenches"],
            "ingredients": rec["ingredients"],
            "products": rec["products"],
            "workAmount": rec["workAmount"],
            "research": rec["research"],
            "skill": rec["skill"],
        }
        for prod_dn in rec["products"]:
            if prod_dn in items:
                items[prod_dn]["cb"].append(rec_obj)
        seen_ing = set()
        for ing in rec["ingredients"]:
            for idn in ing.get("defs", []):
                if idn in items and idn not in seen_ing:
                    seen_ing.add(idn)
                    items[idn]["ui"].append(rec_obj)

    # 4. Also register Buildings & recipeMaker items into usedIn for every ingredient they consume!
    for dn, it in items.items():
        for rec in it["cb"]:
            if rec["kind"] in ("build", "craft"):
                for ing in rec["ingredients"]:
                    for idn in ing.get("defs", []):
                        if idn in items and idn != dn:
                            items[idn]["ui"].append({
                                "recipe": rec["recipe"],
                                "kind": rec["kind"],
                                "workbenches": rec["workbenches"],
                                "ingredients": rec["ingredients"],
                                "products": rec["products"],
                                "workAmount": rec["workAmount"],
                                "research": rec["research"],
                            })

    # Compact recipe lists (dedupe identical products/recipes)
    for dn, it in items.items():
        # Dedupe usedIn by recipe id
        seen = set()
        dedup_ui = []
        for u in it["ui"]:
            rk = u["recipe"]
            if rk in seen:
                continue
            seen.add(rk)
            dedup_ui.append(u)
        it["ui"] = dedup_ui[:40]
        if not it["dr"] if "dr" in it else False:
            del it["dr"]

    # Save compact items_db.json + inject 9-lang labels for top vanilla crafting ingredients
    VANILLA_LABELS = {
        "Steel": {"en":"Steel","ru":"Сталь","zh":"钢铁","ja":"スチール","pt":"Aço","pt-BR":"Aço","es":"Acero","tr":"Çelik","uk":"Сталь"},
        "Jade": {"en":"Jade","ru":"Нефрит","zh":"翡翠","ja":"ヒスイ","pt":"Jade","pt-BR":"Jade","es":"Jade","tr":"Yeşim","uk":"Нефрит"},
        "Cloth": {"en":"Cloth","ru":"Ткань","zh":"布","ja":"布","pt":"Tecido","pt-BR":"Tecido","es":"Tela","tr":"Kumaş","uk":"Тканина"},
        "ComponentIndustrial": {"en":"Component","ru":"Компонент","zh":"零部件","ja":"コンポーネント","pt":"Componente","pt-BR":"Componente","es":"Componente","tr":"Bileşen","uk":"Компонент"},
        "ComponentSpacer": {"en":"Advanced component","ru":"Продв. компонент","zh":"高级零部件","ja":"先進コンポーネント","pt":"Componente avançado","pt-BR":"Componente avançado","es":"Componente avanzado","tr":"Gelişmiş bileşen","uk":"Прод. компонент"},
        "WoodLog": {"en":"Wood","ru":"Древесина","zh":"原木","ja":"木材","pt":"Madeira","pt-BR":"Madeira","es":"Madera","tr":"Odun","uk":"Деревина"},
        "DevilstrandCloth": {"en":"Devilstrand","ru":"Дьяволткань","zh":"魔菇布","ja":"デビルストランド","pt":"Teia do Diabo","pt-BR":"Fio do Diabo","es":"Hilo del Diablo","tr":"Şeytan İpliği","uk":"Дияволтканина"},
        "Gold": {"en":"Gold","ru":"Золото","zh":"黄金","ja":"金","pt":"Ouro","pt-BR":"Ouro","es":"Oro","tr":"Altın","uk":"Золото"},
        "Silver": {"en":"Silver","ru":"Серебро","zh":"白银","ja":"シルバー","pt":"Prata","pt-BR":"Prata","es":"Plata","tr":"Gümüş","uk":"Срібло"},
        "MedicineHerbal": {"en":"Herbal medicine","ru":"Лечебные травы","zh":"草药","ja":"薬草","pt":"Medicina herbal","pt-BR":"Remédio herbal","es":"Medicina herbal","tr":"Bitkisel ilaç","uk":"Лікувальні трави"},
        "MedicineIndustrial": {"en":"Medicine","ru":"Медикаменты","zh":"医药","ja":"医薬品","pt":"Medicina","pt-BR":"Medicina","es":"Medicina","tr":"İlaç","uk":"Медикаменти"},
        "Plasteel": {"en":"Plasteel","ru":"Пласталь","zh":"玻璃钢","ja":"プラスチール","pt":"Plasteel","pt-BR":"Plasteel","es":"Plastiacero","tr":"Plaçelik","uk":"Пласталь"},
        "Uranium": {"en":"Uranium","ru":"Уран","zh":"铀","ja":"ウラン","pt":"Urânio","pt-BR":"Urânio","es":"Uranio","tr":"Uranyum","uk":"Уран"},
        "ThrumboHorn": {"en":"Thrumbo horn","ru":"Рог трумбо","zh":"敲击兽角","ja":"スランボの角","pt":"Chifre de trumbo","pt-BR":"Chifre de trumbo","es":"Cuerno de trumbo","tr":"Thrumbo boynuzu","uk":"Ріг трумбо"},
        "ElephantTusk": {"en":"Elephant tusk","ru":"Бивень слона","zh":"象牙","ja":"ゾウの牙","pt":"Presa de elefante","pt-BR":"Presa de elefante","es":"Colmillo de elefante","tr":"Fil dişi","uk":"Бивень слона"},
        "Luciferium": {"en":"Luciferium","ru":"Люциферий","zh":"魔鬼素","ja":"ルシフェリウム","pt":"Luciferium","pt-BR":"Luciferium","es":"Luciferium","tr":"Luciferium","uk":"Люциферій"},
        "Neutroamine": {"en":"Neutroamine","ru":"Нейтроамин","zh":"中性胺","ja":"ニュートロアミン","pt":"Neutroamina","pt-BR":"Neutroamina","es":"Neutroamina","tr":"Nötroamin","uk":"Нейтроамін"},
        "Chemfuel": {"en":"Chemfuel","ru":"Химтопливо","zh":"化合燃料","ja":"化合燃料","pt":"Combustível químico","pt-BR":"Combustível químico","es":"Combustible químico","tr":"Kimyasal yakıt","uk":"Хімпаливо"},
        "SmokeleafLeaves": {"en":"Smokeleaf leaves","ru":"Листья дымолиста","zh":"大麻叶","ja":"スモークリーフの葉","pt":"Folhas de fumo","pt-BR":"Folhas de erva-fumo","es":"Hojas de hojahumo","tr":"Dumanotu yaprağı","uk":"Листя димолиста"},
        "PsychoidLeaves": {"en":"Psychoid leaves","ru":"Листья психолиста","zh":"精神叶","ja":"サイコイドの葉","pt":"Folhas de psicoide","pt-BR":"Folhas de psicoide","es":"Hojas de psicoide","tr":"Psikoid yaprağı","uk":"Листя психолиста"},
        "BlocksGranite": {"en":"Granite blocks","ru":"Гранитные блоки","zh":"花岗岩砖","ja":"花崗岩ブロック","pt":"Blocos de granito","pt-BR":"Blocos de granito","es":"Bloques de granito","tr":"Granit bloklar","uk":"Гранітні блоки"},
        "Synthread": {"en":"Synthread","ru":"Синтоткань","zh":"合成纤维","ja":"シンスレッド","pt":"Sintotela","pt-BR":"Sintofio","es":"Sinthilo","tr":"Sentez iplik","uk":"Синтотканина"},
        "Hyperweave": {"en":"Hyperweave","ru":"Гиперткань","zh":"超织物","ja":"ハイパーウィーブ","pt":"Hipertecido","pt-BR":"Hipertecido","es":"Hipertejido","tr":"Hiperdokuma","uk":"Гіпертканина"},
        "Leather_Plain": {"en":"Plainleather","ru":"Обычная кожа","zh":"普通皮革","ja":"普通の革","pt":"Couro comum","pt-BR":"Couro comum","es":"Cuero común","tr":"Düz deri","uk":"Звичайна шкіра"},
        "ElectricStove": {"en":"Electric stove","ru":"Электроплита","zh":"电灶","ja":"電気コンロ","pt":"Fogão elétrico","pt-BR":"Fogão elétrico","es":"Cocina eléctrica","tr":"Elektrikli ocak","uk":"Електроплита"},
        "FueledStove": {"en":"Fueled stove","ru":"Топливная плита","zh":"燃料灶","ja":"燃料コンロ","pt":"Fogão a combustível","pt-BR":"Fogão a combustível","es":"Cocina de leña","tr":"Yakıtlı ocak","uk":"Паливна плита"},
        "DrugLab": {"en":"Drug lab","ru":"Лаборатория","zh":"制药台","ja":"ドラッグ精製台","pt":"Laboratório de drogas","pt-BR":"Lab. de drogas","es":"Lab. de drogas","tr":"İlaç tezgahı","uk":"Лабораторія"},
        "TableMachining": {"en":"Machining table","ru":"Станок","zh":"机械加工台","ja":"精密工作台","pt":"Mesa de maquinação","pt-BR":"Mesa de usinagem","es":"Mesa de mecanizado","tr":"İşleme tezgahı","uk":"Верстат"},
        "ElectricSmithy": {"en":"Electric smithy","ru":"Электрокузня","zh":"电锻造台","ja":"電気鍛冶場","pt":"Forja elétrica","pt-BR":"Forja elétrica","es":"Forja eléctrica","tr":"Elektrikli demirci","uk":"Електрокузня"},
        "FueledSmithy": {"en":"Fueled smithy","ru":"Топливная кузня","zh":"燃料锻造台","ja":"燃料鍛冶場","pt":"Forja a combustível","pt-BR":"Forja a combustível","es":"Forja de leña","tr":"Yakıtlı demirci","uk":"Паливна кузня"},
        "HandTailoringBench": {"en":"Hand tailor bench","ru":"Ручная швейная","zh":"手动缝纫台","ja":"ミシン台(手動)","pt":"Bancada de costura","pt-BR":"Mesa de costura","es":"Banco de sastre","tr":"Terzi tezgahı","uk":"Ручний швейний"},
        "ElectricTailoringBench": {"en":"Electric tailor bench","ru":"Эл. швейная","zh":"电动缝纫台","ja":"ミシン台(電動)","pt":"Bancada elétrica","pt-BR":"Mesa elétrica","es":"Banco eléctrico","tr":"El. terzi tezgahı","uk":"Ел. швейний"},
        "TableSculpting": {"en":"Art bench","ru":"Верстак скульптора","zh":"雕塑台","ja":"彫刻台","pt":"Bancada de arte","pt-BR":"Bancada de arte","es":"Mesa de arte","tr":"Sanat tezgahı","uk":"Верстат скульптора"},
        "CraftingSpot": {"en":"Crafting spot","ru":"Место ремесла","zh":"手工点","ja":"工作スポット","pt":"Local de criação","pt-BR":"Local de criação","es":"Lugar de fabricación","tr":"Üretim yeri","uk":"Місце ремесла"},
    }
    lbl_path = DATA_DIR / "labels.json"
    if lbl_path.exists():
        lbls = json.loads(lbl_path.read_text(encoding="utf-8"))
        for vk, vm in VANILLA_LABELS.items():
            lbls.setdefault(vk, {}).update({k: v for k, v in vm.items() if k == "en" or v != vm["en"]})
        lbl_path.write_text(json.dumps(lbls, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    (DATA_DIR / "items_db.json").write_text(
        json.dumps(items, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )

    # Save per-language item descriptions (loaded lazily only when needed!)
    for lang in ALL_LANGS:
        dmap = {}
        for dn in items:
            entry = descs.get(dn) or {}
            txt = entry.get(lang) or (entry.get("en") if lang == "en" else "")
            if txt:
                dmap[dn] = txt
        (ITEM_DESCS_DIR / f"{lang}.json").write_text(
            json.dumps(dmap, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
        )

    # 5. Enrich ecosystem.json addons with 9-lang summaries, sub-pages, icons, and real counts!
    eco_path = DATA_DIR / "ecosystem.json"
    if eco_path.exists():
        eco = json.loads(eco_path.read_text(encoding="utf-8"))
        # Load overview snippets from content/addons/*.json
        ov_snippets: dict[str, dict[str, str]] = {}
        ov_titles: dict[str, dict[str, str]] = {}
        for jf in sorted((WIKI_ROOT / "content" / "addons").glob("*.json")):
            d = json.loads(jf.read_text(encoding="utf-8"))
            aid = d["id"].split("/")[1]
            ov_snippets[aid] = {lang: ldata.get("snippet", "") for lang, ldata in d.get("locales", {}).items()}
            ov_titles[aid] = {lang: ldata.get("title", "") for lang, ldata in d.get("locales", {}).items()}
        # Load sub-pages from content/addons_sub/*.json
        sub_pages_map: dict[str, list[dict]] = {}
        sub_dir = WIKI_ROOT / "content" / "addons_sub"
        if sub_dir.exists():
            for jf in sorted(sub_dir.glob("*.json")):
                d = json.loads(jf.read_text(encoding="utf-8"))
                parts = d["id"].split("/")
                if len(parts) >= 3:
                    aid = parts[1]
                    sub_pages_map.setdefault(aid, []).append({
                        "id": d["id"],
                        "titles": {lang: ldata.get("title", "") for lang, ldata in d.get("locales", {}).items()},
                    })
        for addon in eco.get("addons", []):
            aid = addon["id"]
            if aid in ov_snippets:
                addon["summaries"] = ov_snippets[aid]
            if aid in ov_titles:
                addon["titles"] = ov_titles[aid]
            addon["subPages"] = sub_pages_map.get(aid, [])
            # Attach icon path + recipe flags to every catalog entry
            for entry in addon.get("catalog", []):
                dn = entry.get("defName", "")
                if dn in items:
                    if items[dn]["i"]:
                        entry["icon"] = items[dn]["i"]
                    entry["hasRecipe"] = bool(items[dn]["cb"] or items[dn]["ui"])
                    entry["itemKind"] = items[dn]["k"]
        eco_path.write_text(json.dumps(eco, ensure_ascii=False, indent=2), encoding="utf-8")

    with_icons = sum(1 for it in items.values() if it["i"])
    with_cb = sum(1 for it in items.values() if it["cb"])
    with_ui = sum(1 for it in items.values() if it["ui"])
    icon_mb = sum(f.stat().st_size for f in ICONS_DIR.glob("*.png")) / 1024 / 1024
    print(f"Extracted {len(items)} items ({with_icons} with real PNG icons, {with_cb} with craftedBy, {with_ui} with usedIn)")
    print(f"Unique icons copied: {len(copied_by_src)} ({icon_mb:.2f} MB)")
    print(f"items_db.json size: {(DATA_DIR / 'items_db.json').stat().st_size / 1024:.1f} KB")
    # Print sanity samples
    for s in ("ManaPotion", "TM_Arcalleum", "TM_Manaweave", "RawMagicyte", "TM_AetherPump", "TM_ManaCrystal_Pure", "TM_AM_PurifyingTonic"):
        it = items.get(s)
        if it:
            print(f"  SAMPLE {s:24s} kind={it['k']:10s} icon={bool(it['i'])} cb={len(it['cb'])} ui={len(it['ui'])}")


if __name__ == "__main__":
    main()
