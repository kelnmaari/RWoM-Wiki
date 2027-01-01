# -*- coding: utf-8 -*-
r"""
Static site builder for RWoM-Wiki (zero external Python dependencies).
Reads:
  - D:\golang\RWoM\RWoM-Wiki\wiki\**\*.md (+ all PNG images)
  - D:\golang\RWoM\RWoM-Wiki\content\**\*.json (deep 9-language articles)
  - D:\golang\RWoM\RWoM-Wiki\data\ecosystem.json, bestiary.json, labels.json
  - Build-time only: descriptions.json, classes_full.json, abilities_full.json, research_full.json
  - Build-time i18n packs: data/i18n_packs/{ui_terms,classes_i18n,research_i18n,abilities_<lang>}.json
Writes:
  - D:\golang\RWoM\RWoM-Wiki\dist\ (ready for GitHub Pages)
"""
from __future__ import annotations
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIKI_DIR = ROOT / "wiki"
CONTENT_DIR = ROOT / "content"
DATA_DIR = ROOT / "data"
PACKS_DIR = DATA_DIR / "i18n_packs"
PUBLIC_DIR = ROOT / "public"
ASSETS_DIR = ROOT / "assets"
DIST_DIR = ROOT / "dist"

ALL_LANGS = ["en", "ru", "zh", "ja", "pt", "pt-BR", "es", "tr", "uk"]

INFO_LABELS = {
    "name": "Name", "title": "Title", "type": "Type", "role": "Role",
    "resource": "Resource", "trait": "Trait", "abilities": "Abilities",
    "progression": "Progression", "cost": "Cost", "cooldown": "Cooldown",
    "range": "Range", "value": "Value", "packageId": "Package ID",
    "version": "Version", "gameVersion": "Game", "requires": "Requires",
    "workshop": "Workshop", "github": "GitHub", "techLevel": "Tech Level",
    "baseCost": "Base Cost", "prereq": "Prerequisites", "damage": "Damage",
    "armorPen": "Armor Pen", "burst": "Burst", "rpm": "RPM", "dps": "DPS",
    "mass": "Mass", "craft": "Craft", "buy": "Market Value", "tech": "Tech Level",
    "pre": "Prerequisites", "post": "Unlocks", "defName": "DefName",
}


def load_json_opt(path: Path, default):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def norm_key(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", name.lower()).strip()


def cap_first(s: str) -> str:
    if not s:
        return s
    return s[:1].upper() + s[1:] if s[0].islower() else s


def base_def(dn: str) -> str:
    return re.sub(r"_(?:I|II|III|IV|V)$", "", dn)


def clean_pawn_tokens(text: str) -> str:
    text = text.replace("[PAWN_pronoun] has ", "they have ")
    text = text.replace("[PAWN_Pronoun] has ", "They have ")
    text = text.replace("[PAWN_pronoun] is ", "they are ")
    text = text.replace("[PAWN_Pronoun] is ", "They are ")
    text = text.replace("[PAWN_possessive]", "their")
    text = text.replace("[PAWN_Possessive]", "Their")
    text = text.replace("[PAWN_pronoun]", "they")
    text = text.replace("[PAWN_Pronoun]", "They")
    text = text.replace("[PAWN_objective]", "them")
    text = text.replace("[PAWN_nameDef]", "the pawn")
    text = text.replace("{PAWN_nameDef}", "the pawn")
    return text


def build_media_map() -> dict[str, str]:
    media_out = DIST_DIR / "media"
    media_out.mkdir(parents=True, exist_ok=True)
    mapping: dict[str, str] = {}
    for p in sorted(WIKI_DIR.rglob("*.png")):
        fname = p.name
        key = fname.lower()
        dst = media_out / fname
        if not dst.exists() or p.stat().st_size != dst.stat().st_size:
            shutil.copy2(p, dst)
        mapping[key] = f"media/{fname}"
        mapping[key.replace(" ", "_")] = f"media/{fname}"
        mapping[key.replace("_", " ")] = f"media/{fname}"
    return mapping


def copy_public():
    if not PUBLIC_DIR.exists():
        return
    for src in PUBLIC_DIR.rglob("*"):
        if src.is_file():
            rel = src.relative_to(PUBLIC_DIR)
            dst = DIST_DIR / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)


def parse_inline(text: str, media_map: dict[str, str], page_lookup: dict[str, str], lang: str = "en") -> str:
    code_tokens: list[str] = []

    def stash_code(m):
        code_tokens.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00CODE{len(code_tokens) - 1}\x00"

    text = clean_pawn_tokens(text)
    text = re.sub(r"<code>(.*?)</code>", stash_code, text, flags=re.S | re.I)
    text = re.sub(r"`([^`]+)`", stash_code, text)
    text = re.sub(r"<br\s*/?>", "\x00BR\x00", text, flags=re.I)

    text = text.replace("&amp;", "&")
    text = html.escape(text, quote=False)

    def repl_file(m):
        inner = m.group(1).strip()
        parts = inner.split("|")
        fname = parts[0].strip()
        key = fname.lower()
        url = media_map.get(key) or media_map.get(key.replace(" ", "_"))
        width = None
        alt = fname
        for part in parts[1:]:
            pm = re.match(r"^(\d+)px$", part.strip(), re.I)
            if pm:
                width = int(pm.group(1))
            elif part.strip().lower() not in ("center", "left", "right", "thumb", "frameless", "border"):
                alt = part.strip()
        if not url:
            return f'<span class="missing-img" title="{html.escape(fname)}">[img: {html.escape(fname)}]</span>'
        if width and width <= 64:
            cls = "wiki-icon"
            style = f"width:{width}px;height:auto;"
        elif width:
            cls = "wiki-figure-img"
            style = f"max-width:min(100%,{width}px);"
        else:
            cls = "wiki-figure-img"
            style = "max-width:100%;"
        return f'<img class="{cls}" style="{style}" src="{url}" alt="{html.escape(alt)}" loading="lazy" />'

    text = re.sub(r"\[\[File:([^\]]+)\]\]", repl_file, text, flags=re.I)
    text = re.sub(
        r"\[(https?://[^\s\]]+)\s+([^\]]+)\]",
        lambda m: f'<a href="{html.escape(m.group(1))}" target="_blank" rel="noopener">{m.group(2).strip()}</a>',
        text,
    )
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        lambda m: f'<a href="{html.escape(m.group(2))}" target="_blank" rel="noopener">{m.group(1)}</a>',
        text,
    )

    def repl_link(m):
        inner = m.group(1)
        parts = inner.split("|", 1)
        target = parts[0].strip()
        label = parts[1].strip() if len(parts) > 1 else target.split("/")[-1].replace("_", " ")
        if target.lower().startswith(":category:"):
            target = target[10:]
        elif target.lower().startswith("category:"):
            return ""
        if target.startswith("addon:"):
            return f'<a class="wikilink" href="#/{lang}/addon/{target[6:]}">{label}</a>'
        if target == "view:bestiary":
            return f'<a class="wikilink" href="#/{lang}/bestiary">{label}</a>'
        if target == "view:calculator":
            return f'<a class="wikilink" href="#/{lang}/calculator">{label}</a>'
        if target == "view:addons":
            return f'<a class="wikilink" href="#/{lang}/addons">{label}</a>'
        pid = page_lookup.get(norm_key(target)) or page_lookup.get(norm_key(target.split("/")[-1]))
        if pid:
            return f'<a class="wikilink" href="#/{lang}/page/{pid}">{label}</a>'
        return f'<span class="wikilink-unresolved">{label}</span>'

    text = re.sub(r"\[\[([^\]]+)\]\]", repl_link, text)
    text = re.sub(r"\{\{[^{}]*\}\}", "", text)
    text = re.sub(r"'''(.+?)'''", r"<strong>\1</strong>", text)
    text = re.sub(r"''(.+?)''", r"<em>\1</em>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", text)

    text = text.replace("\x00BR\x00", "<br/>")
    for i, tok in enumerate(code_tokens):
        text = text.replace(f"\x00CODE{i}\x00", tok)
    return text


def render_template_block(tpl_name: str, tpl_lines: list[str], media_map: dict[str, str], page_lookup: dict[str, str], lang: str):
    low = tpl_name.lower().strip()
    if low in ("rwom", "navbox"):
        return "", {}

    fields: dict[str, str] = {}
    cur_key = None
    for ln in tpl_lines:
        m = re.match(r"^\|\s*([A-Za-z0-9_ ]+?)\s*=\s*(.*)$", ln)
        if m:
            cur_key = m.group(1).strip()
            fields[cur_key] = m.group(2).strip()
        elif cur_key:
            fields[cur_key] = (fields[cur_key] + " " + ln.strip()).strip()

    if low == "home table":
        hdr = fields.get("header", "").strip()
        body = re.sub(r"</?(?:span|div)[^>]*>", "", fields.get("body", "").strip()).strip()
        hdr_html = f"<strong>{parse_inline(hdr, media_map, page_lookup, lang)}</strong><br/>" if hdr else ""
        return f'<div class="callout callout-note">{hdr_html}{parse_inline(body, media_map, page_lookup, lang)}</div>', fields

    img_html = ""
    img_raw = fields.get("image", "").strip()
    if img_raw:
        fn_m = re.match(r"^\[\[File:([^\]|]+)", img_raw, re.I)
        fn = fn_m.group(1).strip() if fn_m else img_raw
        url = media_map.get(fn.lower()) or media_map.get(fn.lower().replace(" ", "_"))
        if url:
            img_html = f'<img class="infobox-img" src="{url}" alt="{html.escape(fields.get("name") or fields.get("title") or tpl_name)}" loading="lazy" />'

    title = html.unescape(fields.get("name") or fields.get("title") or "").strip()
    rows = []
    for k, v in fields.items():
        if k in ("image", "name", "title") or not v or v == "—":
            continue
        val_disp = html.unescape(v).strip()
        if k in ("workshop", "github") and val_disp.startswith("http"):
            val_html = f'<a href="{html.escape(val_disp)}" target="_blank" rel="noopener">↗ {html.escape(k.capitalize())}</a>'
        elif k in ("trait", "defName") or re.match(r"^TM_[A-Za-z0-9_]+$", val_disp):
            val_html = f"<code>{html.escape(val_disp)}</code>"
        else:
            val_html = parse_inline(val_disp, media_map, page_lookup, lang)
        lbl = INFO_LABELS.get(k, k.replace("_", " ").capitalize())
        rows.append(f'<div class="infobox-row"><span class="infobox-k">{html.escape(lbl)}</span><span class="infobox-v">{val_html}</span></div>')

    hdr_block = f'<div class="infobox-title">{html.escape(title)}<span class="badge">{html.escape(tpl_name)}</span></div>' if title else ""
    card = f'<div class="infobox-card">{img_html}<div class="infobox-body">{hdr_block}<div class="infobox-grid">{"".join(rows)}</div></div></div>'
    return card, fields


def render_wiki_body(raw: str, media_map: dict[str, str], page_lookup: dict[str, str], lang: str = "en"):
    lines = raw.splitlines()
    out: list[str] = []
    toc: list[dict] = []
    meta_fields: dict[str, str] = {}
    in_mw_table = False
    in_md_table = False
    md_table_rows: list[list[str]] = []
    table_rows: list[str] = []
    current_row_cells: list[tuple[bool, str]] = []
    in_list = False
    list_tag = "ul"
    in_code = False
    code_lang = ""
    code_buf: list[str] = []
    in_callout = False
    callout_kind = "note"
    callout_buf: list[str] = []
    in_tpl = False
    tpl_name = ""
    tpl_lines: list[str] = []

    def close_list():
        nonlocal in_list
        if in_list:
            out.append(f"</{list_tag}>")
            in_list = False

    def flush_mw_table_row():
        nonlocal current_row_cells
        if not current_row_cells:
            return
        tds = [f"<{'th' if is_h else 'td'}>{parse_inline(c.strip(), media_map, page_lookup, lang)}</{'th' if is_h else 'td'}>" for is_h, c in current_row_cells]
        table_rows.append("<tr>" + "".join(tds) + "</tr>")
        current_row_cells = []

    def close_mw_table():
        nonlocal in_mw_table, table_rows
        if in_mw_table:
            flush_mw_table_row()
            out.append('<div class="table-wrap"><table class="wikitable">' + "".join(table_rows) + "</table></div>")
            table_rows = []
            in_mw_table = False

    def close_md_table():
        nonlocal in_md_table, md_table_rows
        if not in_md_table:
            return
        if md_table_rows:
            rows_html = []
            for r_idx, cols in enumerate(md_table_rows):
                tag = "th" if r_idx == 0 else "td"
                cells = "".join(f"<{tag}>{parse_inline(c.strip(), media_map, page_lookup, lang)}</{tag}>" for c in cols)
                rows_html.append(f"<tr>{cells}</tr>")
            out.append('<div class="table-wrap"><table class="wikitable">' + "".join(rows_html) + "</table></div>")
        md_table_rows = []
        in_md_table = False

    def close_callout():
        nonlocal in_callout, callout_buf
        if in_callout:
            inner = "<br/>".join(parse_inline(ln, media_map, page_lookup, lang) for ln in callout_buf if ln.strip())
            out.append(f'<div class="callout callout-{callout_kind}">{inner}</div>')
            callout_buf = []
            in_callout = False

    cleaned_lines = [ln for ln in lines if not (ln.strip().startswith("<mainpage-") or re.match(r"^\[\[Category:[^\]]+\]\]$", ln.strip(), re.I))]

    for ln in cleaned_lines:
        s = ln.strip()
        if in_tpl:
            if s.endswith("}}"):
                before = s[:-2].strip()
                if before:
                    tpl_lines.append(before)
                tpl_html, fields = render_template_block(tpl_name, tpl_lines, media_map, page_lookup, lang)
                if fields and not meta_fields:
                    meta_fields = fields
                if tpl_html:
                    out.append(tpl_html)
                in_tpl = False
                tpl_name = ""
                tpl_lines = []
            else:
                tpl_lines.append(s)
            continue

        if s.startswith("{{") and not s.endswith("}}") and not in_code:
            close_list(); close_md_table(); close_mw_table(); close_callout()
            rest = s[2:].strip()
            if "|" in rest:
                tn, first_arg = rest.split("|", 1)
                tpl_name = tn.strip()
                tpl_lines = ["|" + first_arg.strip()]
            else:
                tpl_name = rest
                tpl_lines = []
            in_tpl = True
            continue

        if s.startswith("```"):
            close_list(); close_md_table(); close_callout()
            if not in_code:
                in_code = True
                code_lang = s[3:].strip()
                code_buf = []
            else:
                cls = f' class="formula-block lang-{html.escape(code_lang)}"' if code_lang else ' class="formula-block"'
                out.append(f"<pre{cls}><code>{html.escape(chr(10).join(code_buf))}</code></pre>")
                in_code = False; code_lang = ""; code_buf = []
            continue
        if in_code:
            code_buf.append(ln)
            continue

        if s.startswith(">"):
            close_list(); close_md_table()
            body_q = s[1:].strip()
            cm = re.match(r"^\[!(NOTE|TIP|WARNING|CAUTION|IMPORTANT)\]\s*(.*)$", body_q, re.I)
            if cm:
                if in_callout:
                    close_callout()
                in_callout = True
                kind = cm.group(1).lower()
                callout_kind = "warn" if kind in ("warning", "caution") else ("tip" if kind == "tip" else "note")
                callout_buf = [cm.group(2)] if cm.group(2) else []
            else:
                if not in_callout:
                    in_callout = True; callout_kind = "note"; callout_buf = []
                callout_buf.append(body_q)
            continue
        elif in_callout:
            close_callout()

        if s.startswith("|") and s.endswith("|") and "|" in s[1:-1]:
            close_list()
            inner = s[1:-1]
            if re.match(r"^[\s|:\-]+$", inner):
                in_md_table = True; continue
            md_table_rows.append(inner.split("|"))
            in_md_table = True
            continue
        elif in_md_table:
            close_md_table()

        if s.startswith("{|"):
            close_list(); in_mw_table = True; table_rows = []; current_row_cells = []
            continue
        if in_mw_table:
            if s.startswith("|}"):
                close_mw_table(); continue
            if s.startswith("|-"):
                flush_mw_table_row(); continue
            if s.startswith("!"):
                for cell in s[1:].strip().split("!!"):
                    current_row_cells.append((True, cell.split("|", 1)[-1] if re.match(r"^[a-z\-]+\s*=", cell.strip(), re.I) else cell))
                continue
            if s.startswith("|"):
                for cell in s[1:].strip().split("||"):
                    current_row_cells.append((False, cell))
                continue
            if current_row_cells and s:
                is_h, prev = current_row_cells[-1]
                current_row_cells[-1] = (is_h, prev + " " + s)
            continue

        mw_h = re.match(r"^(={1,4})\s*(.+?)\s*\1$", s)
        md_h = re.match(r"^(#{1,4})\s+(.+)$", s)
        if mw_h or md_h:
            close_list()
            level = len((mw_h or md_h).group(1))
            title_txt = (mw_h or md_h).group(2).strip()
            ascii_slug = re.sub(r"[^a-z0-9]+", "-", title_txt.lower()).strip("-")
            slug = f"{ascii_slug}-{len(toc)}" if ascii_slug else f"sec-{len(toc)}"
            if level >= 2:
                toc.append({"level": level, "title": html.unescape(re.sub(r"<[^>]+>|`|\*\*", "", title_txt)).strip(), "id": slug})
            out.append(f'<h{min(4, level)} id="{slug}">{parse_inline(title_txt, media_map, page_lookup, lang)}</h{min(4, level)}>')
            continue

        lm = re.match(r"^(\*{1,2}|-)\s+(.+)$", s)
        om = re.match(r"^(\d+)\.\s+(.+)$", s)
        if lm:
            if in_list and list_tag != "ul":
                close_list()
            if not in_list:
                list_tag = "ul"; out.append("<ul>"); in_list = True
            sub_cls = ' class="sub-item"' if (lm.group(1) == "**" or (ln.startswith("  ") and not lm.group(1).startswith("*"))) else ""
            out.append(f"<li{sub_cls}>{parse_inline(lm.group(2), media_map, page_lookup, lang)}</li>")
            continue
        elif om:
            if in_list and list_tag != "ol":
                close_list()
            if not in_list:
                list_tag = "ol"; out.append("<ol>"); in_list = True
            out.append(f"<li>{parse_inline(om.group(2), media_map, page_lookup, lang)}</li>")
            continue
        else:
            close_list()

        if not s:
            continue
        if s == "---":
            out.append("<hr/>"); continue
        if s.startswith("{{") and s.endswith("}}"):
            continue
        if s.startswith("<span") or s.startswith("<div") or s.startswith("</div>"):
            inner = re.sub(r"</?(?:span|div)[^>]*>", "", s).strip()
            if inner:
                out.append(f"<p>{parse_inline(inner, media_map, page_lookup, lang)}</p>")
            continue
        if s.startswith("[[File:") and s.endswith("]]"):
            out.append(f'<figure class="wiki-figure">{parse_inline(s, media_map, page_lookup, lang)}</figure>'); continue

        out.append(f"<p>{parse_inline(s, media_map, page_lookup, lang)}</p>")

    close_list(); close_md_table(); close_mw_table(); close_callout()
    if in_code and code_buf:
        out.append(f'<pre class="formula-block"><code>{html.escape(chr(10).join(code_buf))}</code></pre>')
    return "\n".join(out), toc, meta_fields


def classify_section(rel_posix: str) -> str:
    if rel_posix.startswith("Addons/"): return "Addons"
    if rel_posix.startswith("Core/"): return "Core"
    if rel_posix.startswith("Integrations/"): return "Integrations"
    if rel_posix.startswith("Templates/"): return "Templates"
    if rel_posix.startswith("RWoM/Systems/"): return "Systems"
    if rel_posix.startswith("RWoM/Classes/"): return "Classes"
    if rel_posix.startswith("RWoM/Spells/"): return "Spells & Skills"
    if rel_posix.startswith("RWoM/World_and_Factions/"): return "World & Factions"
    if rel_posix.startswith("RWoM/"): return "RWoM Core"
    return "General"


def ui_term(ui_terms: dict, cat: str, key: str, lang: str, fallback: str | None = None) -> str:
    d = (ui_terms.get(cat) or {}).get(key)
    if d:
        return d.get(lang) or d.get("en") or fallback or key
    return fallback if fallback is not None else key


def get_ability_loc(dn: str, lang: str, abilities_full: dict, ab_packs: dict, labels: dict, descs: dict) -> tuple[str, str]:
    full = abilities_full.get(dn, {})
    bdn = base_def(dn)
    pack = ab_packs.get(lang, {}) if lang != "en" else {}

    lbl = ""
    dsc = ""
    if lang == "en":
        lbl = full.get("label") or (labels.get(dn) or {}).get("en") or ""
        dsc = full.get("description") or (descs.get(dn) or {}).get("en") or ""
    else:
        lbl = ((full.get("labels") or {}).get(lang)
               or (pack.get(dn) or {}).get("label")
               or (pack.get(bdn) or {}).get("label")
               or (labels.get(dn) or {}).get(lang)
               or (labels.get(bdn) or {}).get(lang)
               or full.get("label")
               or "")
        dsc = ((full.get("descriptions") or {}).get(lang)
               or (pack.get(dn) or {}).get("description")
               or (pack.get(bdn) or {}).get("description")
               or (descs.get(dn) or {}).get(lang)
               or (descs.get(bdn) or {}).get(lang)
               or full.get("description")
               or "")
    return cap_first(lbl) if lbl else dn, clean_pawn_tokens(dsc)


def render_class_locale(cls: dict, lang: str, media_map: dict, page_lookup: dict, ui_terms: dict, cls_i18n: dict, abilities_full: dict, ab_packs: dict, labels: dict, descs: dict, class_prog: dict | None = None, class_tips: dict | None = None):
    pid = cls["id"]
    ci = cls_i18n.get(pid, {})
    name = (ci.get("name") or {}).get(lang) or (cls.get("labels") or {}).get(lang) or cls["name"]
    name = cap_first(name)
    desc = (ci.get("description") or {}).get(lang) or cls["description"]
    pnote = (ci.get("progressionNote") or {}).get(lang) or cls.get("progressionNote", "")

    h = lambda k, fb: ui_term(ui_terms, "headings", k, lang, fb)
    img_url = media_map.get(cls["image"].lower()) or media_map.get(cls["image"].lower().replace(" ", "_")) if cls.get("image") else ""
    img_html = f'<img class="infobox-img" src="{img_url}" alt="{html.escape(name)}" loading="lazy" />' if img_url else ""

    type_v = ui_term(ui_terms, "classTypes", cls["type"], lang, cls["type"])
    role_v = ui_term(ui_terms, "roles", cls["role"], lang, cls["role"])
    res_v = ui_term(ui_terms, "resources", cls["resource"], lang, cls["resource"])
    prog_raw = cls.get("progression", "")
    prog_v = h("classic_beta", prog_raw) if "Classic" in prog_raw and "Beta" in prog_raw else prog_raw

    trait_lbl = (labels.get(cls["trait"]) or {}).get(lang) or name
    rows_info = [
        (h("type", "Type"), html.escape(type_v)),
        (h("role", "Role"), html.escape(role_v)),
        (h("resource", "Resource"), html.escape(res_v)),
        (h("trait", "Trait"), f'<span class="def-inline" title="{html.escape(cls["trait"])}">{html.escape(cap_first(trait_lbl))}</span>'),
        (h("abilities", "Abilities"), html.escape(str(cls.get("abilitiesCount", len(cls["abilities"]))))),
        (h("progression", "Progression"), html.escape(prog_v)),
    ]
    info_html = (
        f'<div class="infobox-card">{img_html}<div class="infobox-body">'
        f'<div class="infobox-title">{html.escape(name)}<span class="badge">{html.escape(h("class_lbl", "Class"))}</span></div>'
        f'<div class="infobox-grid">'
        + "".join(f'<div class="infobox-row"><span class="infobox-k">{html.escape(k)}</span><span class="infobox-v">{v}</span></div>' for k, v in rows_info)
        + '</div></div></div>'
    )

    body_parts = [info_html, f'<p><strong>{html.escape(name)}</strong> — {html.escape(clean_pawn_tokens(desc)).replace(chr(10), "<br/>")}</p>']
    toc = []

    if cls["abilities"]:
        t_sk = h("default_skills", "Default Skills")
        toc.append({"level": 2, "title": t_sk, "id": "skills-0"})
        body_parts.append(f'<h2 id="skills-0">{html.escape(t_sk)}</h2><ul>')
        seen_base = set()
        for ab in cls["abilities"]:
            dn = ab["defName"]
            if not dn:
                continue
            albl, adsc = get_ability_loc(dn, lang, abilities_full, ab_packs, labels, descs)
            short_d = (adsc or ab["description"]).replace("\n", " ").strip()
            if len(short_d) > 280:
                short_d = short_d[:277].rsplit(" ", 1)[0] + "…"
            # Keep compact bullet per unique rank family or full list
            if base_def(dn) not in seen_base or len(cls["abilities"]) <= 12:
                seen_base.add(base_def(dn))
                body_parts.append(f'<li><strong>{html.escape(albl)}</strong> — {html.escape(short_d)}</li>')
        body_parts.append('</ul>')

    if cls["stats"]:
        t_st = h("stat_modifiers", "Stat Modifiers")
        toc.append({"level": 2, "title": t_st, "id": "stats-1"})
        body_parts.append(f'<h2 id="stats-1">{html.escape(t_st)}</h2><ul>')
        for st in cls["stats"]:
            sn = ui_term(ui_terms, "stats", st["stat"], lang, st["stat"])
            body_parts.append(f'<li>{html.escape(sn)}: <strong>{html.escape(st["val"])}</strong></li>')
        body_parts.append('</ul>')

    if pnote:
        t_pn = h("progression_notes", "Progression & Notes")
        toc.append({"level": 2, "title": t_pn, "id": "prog-2"})
        body_parts.append(f'<h2 id="prog-2">{html.escape(t_pn)}</h2><p>{html.escape(pnote)}</p>')

    # === Rich Class Progression Path (Books, Trials & Spell Stages) ===
    prog_data = class_prog or {}
    tips_data = (class_tips or {}).get(pid, {})
    disc = (prog_data.get("disciplinesByTrait") or {}).get(cls.get("trait", ""))
    if not disc:
        # Fallback match by defName/label (e.g. TM_DisciplineApothecary)
        cname_low = cls.get("name", "").lower()
        for drec in prog_data.get("disciplinesList") or []:
            if (drec.get("label") or "").lower() == cname_low:
                disc = drec
                break

    loc_hdr = {
        "prog_path": {"ru": "Путь развития: книги, испытания и этапы", "en": "Progression Path: Books, Trials & Stages"},
        "books_lbl": {"ru": "Книги класса", "en": "Class Books"},
        "book_fd": {"ru": "Основа (Foundation)", "en": "Foundation Book"},
        "book_ad": {"ru": "Адепт (Adept)", "en": "Adept Book"},
        "book_ms": {"ru": "Мастер (Master Tome)", "en": "Master Tome"},
        "trial_ad": {"ru": "Испытание Адепта", "en": "Adept Trial"},
        "trial_ms": {"ru": "Испытание Мастера", "en": "Master Trial"},
        "stages_lbl": {"ru": "Этапы открытия навыков", "en": "Ability Unlock Stages"},
        "career_hdr": {"ru": "Карьерные и прогрессионные способности", "en": "Career & Progression Abilities"},
        "upg_hdr": {"ru": "Прокачка и приоритет улучшений", "en": "Upgrades & Skill Point Priority"},
        "upg_gen": {
            "ru": "Каждое заклинание/навык улучшается очками способностей по трём веткам: <strong>Мощь</strong> (урон/сила эффекта), <strong>Эффективность</strong> (снижение цены маны/выносливости/ци и/или КД) и <strong>Универсальность</strong> (длительность, радиус, доп. цели/утилита). Нажмите кнопку <em>Авто</em> на панели навыка, чтобы включить автокаст.",
            "en": "Every spell/skill upgrades via ability points across three tracks: <strong>Power</strong> (damage/effect strength), <strong>Efficiency</strong> (lower Mana/Stamina/Chi cost and/or cooldown), and <strong>Versatility</strong> (duration, radius, extra targets/utility). Toggle <em>Auto</em> on the ability bar for smart autocast."
        },
        "tips_hdr": {"ru": "Советы и хитрости (Tips & Tricks)", "en": "Tips & Tricks"},
        "col_stage": {"ru": "Этап", "en": "Stage"},
    }
    lh = lambda k: (loc_hdr[k].get("ru") if lang == "ru" else loc_hdr[k].get("en"))

    if disc and (disc.get("foundationBook") or disc.get("adeptBook") or disc.get("masterBook") or disc.get("spells")):
        t_pp = lh("prog_path")
        toc.append({"level": 2, "title": t_pp, "id": "prog-path"})
        body_parts.append(f'<h2 id="prog-path">{html.escape(t_pp)}</h2>')

        def book_chip(dn: str, role_lbl: str) -> str:
            if not dn:
                return ""
            bl = (labels.get(dn) or {}).get(lang) or (labels.get(dn) or {}).get("en") or dn
            return f'<li><strong>{html.escape(role_lbl)}:</strong> <a class="wikilink" href="#/{lang}/item/{html.escape(dn)}">{html.escape(cap_first(bl))}</a> (<code>{html.escape(dn)}</code>)</li>'

        book_items = (
            book_chip(disc.get("foundationBook", ""), lh("book_fd"))
            + book_chip(disc.get("adeptBook", ""), lh("book_ad"))
            + book_chip(disc.get("masterBook", ""), lh("book_ms"))
        )
        if disc.get("adeptTrialId"):
            book_items += f'<li><strong>{html.escape(lh("trial_ad"))}:</strong> <code>{html.escape(disc["adeptTrialId"])}</code></li>'
        if disc.get("masterTrialId"):
            book_items += f'<li><strong>{html.escape(lh("trial_ms"))}:</strong> <code>{html.escape(disc["masterTrialId"])}</code></li>'
        if book_items:
            body_parts.append(f'<ul>{book_items}</ul>')

        if disc.get("spells"):
            body_parts.append(
                f'<div class="table-wrap"><table class="wikitable">'
                f'<tr><th>{html.escape(lh("col_stage"))}</th><th>{html.escape(h("col_ability", "Ability"))}</th><th>{html.escape(h("col_defname", "DefName"))}</th></tr>'
            )
            for sp in disc["spells"]:
                sdn = sp.get("ability", "")
                sst = sp.get("stage", "")
                slbl, _ = get_ability_loc(sdn, lang, abilities_full, ab_packs, labels, descs)
                body_parts.append(f'<tr><td><span class="badge">{html.escape(sst)}</span></td><td><strong>{html.escape(slbl)}</strong></td><td><code data-no-hydrate>{html.escape(sdn)}</code></td></tr>')
            body_parts.append('</table></div>')

    # === Career & Progression Extra Abilities ===
    career_files = (prog_data.get("careerMap") or {}).get(cls.get("trait", ""), [])
    career_abs = []
    for cf in career_files:
        career_abs.extend((prog_data.get("careerAbilities") or {}).get(cf, []))
    if career_abs:
        t_ca = lh("career_hdr")
        toc.append({"level": 2, "title": t_ca, "id": "career-abs"})
        body_parts.append(
            f'<h2 id="career-abs">{html.escape(t_ca)} ({len(career_abs)})</h2>'
            f'<div class="table-wrap"><table class="wikitable">'
            f'<tr><th>{html.escape(h("col_ability", "Ability"))}</th>'
            f'<th>{html.escape(h("col_defname", "DefName"))}</th>'
            f'<th>{html.escape(h("col_cost", "Cost"))}</th>'
            f'<th>{html.escape(h("col_cd", "CD (s)"))}</th>'
            f'<th>{html.escape(h("col_range", "Range"))}</th>'
            f'<th>{html.escape(h("col_desc", "Description"))}</th></tr>'
        )
        for cab in career_abs:
            cdn = cab["defName"]
            clbl, cdsc = get_ability_loc(cdn, lang, abilities_full, ab_packs, labels, descs)
            cost_val = cab.get("manaCost") or cab.get("staminaCost") or cab.get("chiCost") or cab.get("bloodCost") or "—"
            cd_val = cab.get("baseCooldown") or "—"
            rng_val = cab.get("range") or "—"
            body_parts.append(
                f'<tr><td><strong>{html.escape(clbl)}</strong></td>'
                f'<td><code data-no-hydrate>{html.escape(cdn)}</code></td>'
                f'<td>{html.escape(str(cost_val))}</td>'
                f'<td>{html.escape(str(cd_val))}</td>'
                f'<td>{html.escape(str(rng_val))}</td>'
                f'<td>{html.escape((cdsc or cab.get("description", "")).replace(chr(10), " "))}</td></tr>'
            )
        body_parts.append('</table></div>')

    # === Upgrades & Skill Point Priority ===
    upg_txt = ""
    if isinstance(tips_data.get("upgrades"), dict):
        upg_txt = tips_data["upgrades"].get("ru" if lang == "ru" else "en", "")
    t_up = lh("upg_hdr")
    toc.append({"level": 2, "title": t_up, "id": "upgrades-sec"})
    body_parts.append(f'<h2 id="upgrades-sec">{html.escape(t_up)}</h2>')
    body_parts.append(f'<p>{lh("upg_gen")}</p>')
    if upg_txt:
        body_parts.append(f'<div class="callout callout-note">{parse_inline(upg_txt, media_map, page_lookup, lang)}</div>')

    # === Tailored Tips & Tricks ===
    tips_list = []
    if isinstance(tips_data.get("tips"), dict):
        tips_list = tips_data["tips"].get("ru" if lang == "ru" else "en", []) or []
    if tips_list:
        t_tp = lh("tips_hdr")
        toc.append({"level": 2, "title": t_tp, "id": "tips-sec"})
        body_parts.append(f'<h2 id="tips-sec">{html.escape(t_tp)}</h2><ul>')
        for tip in tips_list:
            body_parts.append(f'<li>{parse_inline(tip, media_map, page_lookup, lang)}</li>')
        body_parts.append('</ul>')

    if cls["abilities"]:
        t_det = f'{h("detailed_abilities", "Detailed Abilities Reference")} ({len(cls["abilities"])})'
        toc.append({"level": 2, "title": t_det, "id": "abilities-3"})
        body_parts.append(
            f'<h2 id="abilities-3">{html.escape(t_det)}</h2>'
            f'<div class="table-wrap"><table class="wikitable">'
            f'<tr><th>{html.escape(h("col_icon", "Icon"))}</th>'
            f'<th>{html.escape(h("col_ability", "Ability"))}</th>'
            f'<th>{html.escape(h("col_defname", "DefName"))}</th>'
            f'<th>{html.escape(h("col_cost", "Cost"))}</th>'
            f'<th>{html.escape(h("col_cd", "CD (s)"))}</th>'
            f'<th>{html.escape(h("col_range", "Range"))}</th>'
            f'<th>{html.escape(h("col_warmup", "Warmup"))}</th>'
            f'<th>{html.escape(h("col_desc", "Description"))}</th></tr>'
        )
        for ab in cls["abilities"]:
            dn = ab["defName"]
            albl, adsc = get_ability_loc(dn, lang, abilities_full, ab_packs, labels, descs)
            ic_url = media_map.get(ab["icon"].lower()) or media_map.get(ab["icon"].lower().replace(" ", "_")) if ab.get("icon") else ""
            ic_html = f'<img class="wiki-icon" style="width:36px;height:auto;" src="{ic_url}" alt="{html.escape(albl)}" loading="lazy" />' if ic_url else ""
            body_parts.append(
                f'<tr><td>{ic_html}</td>'
                f'<td><strong>{html.escape(albl)}</strong></td>'
                f'<td><code data-no-hydrate>{html.escape(dn)}</code></td>'
                f'<td>{html.escape(ab["cost"])}</td>'
                f'<td>{html.escape(ab["cd"])}</td>'
                f'<td>{html.escape(ab["range"])}</td>'
                f'<td>{html.escape(ab["warmup"])}</td>'
                f'<td>{html.escape(adsc or ab["description"]).replace(chr(10), "<br/>")}</td></tr>'
            )
        body_parts.append('</table></div>')

    sources = [
        {"label": "RWoM/v1.7/Defs/AbilityDefs", "url": "https://github.com/kelnmaari/RWoM/tree/main/v1.7/Defs/AbilityDefs"},
        {"label": "RWoM/v1.7/Defs/TraitDefs", "url": "https://github.com/kelnmaari/RWoM/tree/main/v1.7/Defs/TraitDefs"},
    ]
    return name, "".join(body_parts), toc, sources, desc[:180]


def render_spell_locale(raw: str, pid: str, stem: str, lang: str, media_map: dict, page_lookup: dict, ui_terms: dict, abilities_full: dict, ab_packs: dict, labels: dict, descs: dict):
    h = lambda k, fb: ui_term(ui_terms, "headings", k, lang, fb)
    def grab(k):
        m = re.search(rf"\|{k}\s*=\s*(.+)", raw)
        return html.unescape(m.group(1).strip()) if m else ""
    img_raw = grab("image")
    fn_m = re.match(r"^\[\[File:([^\]|]+)", img_raw, re.I)
    img_url = media_map.get(fn_m.group(1).lower()) if fn_m else ""
    img_html = f'<img class="infobox-img" src="{img_url}" alt="{html.escape(stem)}" loading="lazy" />' if img_url else ""

    # Rank rows
    ranks = []
    m_rk = re.search(r"==Ranks==\s*\{\|(.*?)\|\}", raw, re.S)
    if m_rk:
        for block in m_rk.group(1).split("|-")[1:]:
            cols = [c.strip() for c in block.strip().lstrip("|").split("||")]
            if len(cols) >= 6:
                cm = re.search(r"<code>([^<]+)</code>", cols[1], re.I)
                ranks.append({
                    "rank": cols[0],
                    "defName": cm.group(1).strip() if cm else "",
                    "cost": cols[2], "cd": cols[3], "range": cols[4], "warmup": cols[5]
                })

    primary_dn = ranks[0]["defName"] if ranks else ""
    if not primary_dn:
        cm = re.search(r"'''DefName:'''\s*<code>([^<]+)</code>", raw)
        primary_dn = cm.group(1).strip() if cm else ""

    name, full_desc = get_ability_loc(primary_dn, lang, abilities_full, ab_packs, labels, descs) if primary_dn else (grab("name") or stem.replace("_", " "), "")
    if not name or name == primary_dn:
        name = grab("name") or stem.replace("_", " ")
    if not full_desc:
        m_b = re.search(r"\}\}\s*\n+(.+?)(?:\n==|\Z)", raw, re.S)
        full_desc = clean_pawn_tokens(m_b.group(1).strip()) if m_b else ""

    info_rows = []
    for k, lk in (("type", "type"), ("cost", "col_cost"), ("cooldown", "cooldown"), ("range", "col_range")):
        v = grab(k)
        if v and v != "—":
            info_rows.append((h(lk, k.capitalize()), html.escape(v)))
    if primary_dn:
        info_rows.append((h("col_defname", "DefName"), f'<code data-no-hydrate>{html.escape(primary_dn)}</code>'))

    info_html = (
        f'<div class="infobox-card">{img_html}<div class="infobox-body">'
        f'<div class="infobox-title">{html.escape(name)}<span class="badge">{html.escape(h("spell_lbl", "Spell"))}</span></div>'
        f'<div class="infobox-grid">'
        + "".join(f'<div class="infobox-row"><span class="infobox-k">{html.escape(k)}</span><span class="infobox-v">{v}</span></div>' for k, v in info_rows)
        + '</div></div></div>'
    )

    parts = [info_html, f'<p>{html.escape(full_desc).replace(chr(10), "<br/>")}</p>']
    toc = []
    if ranks:
        t_rk = h("ranks", "Ranks")
        toc.append({"level": 2, "title": t_rk, "id": "ranks-0"})
        parts.append(
            f'<h2 id="ranks-0">{html.escape(t_rk)}</h2>'
            f'<div class="table-wrap"><table class="wikitable">'
            f'<tr><th>{html.escape(h("col_rank", "Rank"))}</th>'
            f'<th>{html.escape(h("col_defname", "DefName"))}</th>'
            f'<th>{html.escape(h("col_cost", "Cost"))}</th>'
            f'<th>{html.escape(h("col_cd", "CD (s)"))}</th>'
            f'<th>{html.escape(h("col_range", "Range"))}</th>'
            f'<th>{html.escape(h("col_warmup", "Warmup"))}</th></tr>'
        )
        for rk in ranks:
            rlbl = h("rank_base", "Base") if rk["rank"].lower() == "base" else rk["rank"]
            parts.append(
                f'<tr><td>{html.escape(rlbl)}</td>'
                f'<td><code data-no-hydrate>{html.escape(rk["defName"])}</code></td>'
                f'<td>{html.escape(rk["cost"])}</td><td>{html.escape(rk["cd"])}</td>'
                f'<td>{html.escape(rk["range"])}</td><td>{html.escape(rk["warmup"])}</td></tr>'
            )
        parts.append('</table></div>')

    m_src_cls = re.search(r"'''Class / Group:'''\s*(.+)", raw)
    if m_src_cls:
        t_s = h("source", "Source")
        toc.append({"level": 2, "title": t_s, "id": "source-1"})
        parts.append(f'<h2 id="source-1">{html.escape(t_s)}</h2><p>{parse_inline(m_src_cls.group(1), media_map, page_lookup, lang)}</p>')

    src_file = (abilities_full.get(primary_dn) or {}).get("file") or "v1.7/Defs/AbilityDefs"
    sources = [{"label": f"RWoM/{src_file}", "url": f"https://github.com/kelnmaari/RWoM/blob/main/{src_file}"}]
    return name, "".join(parts), toc, sources, full_desc[:180]


def render_research_locale(raw: str, dn: str, rdata: dict, ri: dict, lang: str, media_map: dict, page_lookup: dict, ui_terms: dict):
    h = lambda k, fb: ui_term(ui_terms, "headings", k, lang, fb)
    def grab(k):
        m = re.search(rf"\|{k}\s*=\s*(.+)", raw)
        return html.unescape(m.group(1).strip()) if m else ""
    fn_m = re.match(r"^\[\[File:([^\]|]+)", grab("image"), re.I)
    img_url = media_map.get(fn_m.group(1).lower()) if fn_m else ""
    img_html = f'<img class="infobox-img" src="{img_url}" alt="{html.escape(dn)}" loading="lazy" />' if img_url else ""

    name = cap_first((ri.get("label") or {}).get(lang) or rdata.get("label") or grab("name") or dn)
    desc = (ri.get("description") or {}).get(lang) or rdata.get("description") or ""
    rows = [
        (h("base_cost", "Base Cost"), html.escape(str(rdata.get("baseCost") or grab("cost")))),
        (h("tech_level", "Tech Level"), html.escape(str(rdata.get("techLevel") or grab("tech")))),
        (h("col_defname", "DefName"), f'<code data-no-hydrate>{html.escape(dn)}</code>'),
    ]
    pre = grab("pre")
    if pre:
        rows.append((h("prereq", "Prerequisites"), parse_inline(pre, media_map, page_lookup, lang)))

    info_html = (
        f'<div class="infobox-card">{img_html}<div class="infobox-body">'
        f'<div class="infobox-title">{html.escape(name)}<span class="badge">{html.escape(h("research_lbl", "Research"))}</span></div>'
        f'<div class="infobox-grid">'
        + "".join(f'<div class="infobox-row"><span class="infobox-k">{html.escape(k)}</span><span class="infobox-v">{v}</span></div>' for k, v in rows)
        + '</div></div></div>'
    )
    body = info_html + f'<p>{html.escape(desc).replace(chr(10), "<br/>")}</p>'
    m_unl = re.search(r"==Unlocks==\s*(.+?)(?:\n==|\Z)", raw, re.S)
    if m_unl:
        body += f'<h2>{html.escape(h("post", "Unlocks"))}</h2><ul>'
        for ln in m_unl.group(1).splitlines():
            s = ln.strip().lstrip("*").strip()
            if s:
                body += f'<li>{parse_inline(s, media_map, page_lookup, lang)}</li>'
        body += '</ul>'
    src_file = rdata.get("file") or "v1.7/Defs/ResearchProjectDefs"
    sources = [{"label": f"RWoM/{src_file}", "url": f"https://github.com/kelnmaari/RWoM/blob/main/{src_file}"}]
    return name, body, [], sources, desc[:180]


def load_deep_content() -> list[dict]:
    if not CONTENT_DIR.exists():
        return []
    docs = []
    for jf in sorted(CONTENT_DIR.rglob("*.json")):
        data = json.loads(jf.read_text(encoding="utf-8"))
        data["_file"] = jf.relative_to(ROOT).as_posix()
        docs.append(data)
    return docs


def main():
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    (DIST_DIR / "data").mkdir(parents=True, exist_ok=True)
    (DIST_DIR / "assets").mkdir(parents=True, exist_ok=True)
    (DIST_DIR / ".nojekyll").write_text("", encoding="utf-8")

    copy_public()
    media_map = build_media_map()
    print(f"Indexed {len(media_map)} media keys.")

    labels = load_json_opt(DATA_DIR / "labels.json", {})
    descs = load_json_opt(DATA_DIR / "descriptions.json", {})
    classes_full = load_json_opt(DATA_DIR / "classes_full.json", {})
    abilities_full = load_json_opt(DATA_DIR / "abilities_full.json", {})
    research_full = load_json_opt(DATA_DIR / "research_full.json", {})
    class_prog_full = load_json_opt(DATA_DIR / "class_progression_full.json", {})
    class_tips = load_json_opt(DATA_DIR / "class_tips.json", {})
    ui_terms = load_json_opt(PACKS_DIR / "ui_terms.json", {})
    classes_i18n = load_json_opt(PACKS_DIR / "classes_i18n.json", {})
    research_i18n = load_json_opt(PACKS_DIR / "research_i18n.json", {})
    ab_packs = {code: load_json_opt(PACKS_DIR / f"abilities_{code}.json", {}) for code in ALL_LANGS if code != "en"}

    md_files = sorted(WIKI_DIR.rglob("*.md"))
    deep_docs = load_deep_content()
    deep_by_id = {d["id"]: d for d in deep_docs}

    page_lookup: dict[str, str] = {}
    pages_meta: list[dict] = []
    search_index = []

    for p in md_files:
        rel = p.relative_to(WIKI_DIR).with_suffix("")
        pid = rel.as_posix()
        page_lookup[norm_key(pid)] = pid
        page_lookup[norm_key(p.stem)] = pid
        if p.name == "Overview.md" and p.parent.parent.name == "Addons":
            addon_id = p.parent.name
            nice = addon_id.replace("RWOM-", "RWoM: ").replace("-", " ")
            page_lookup[norm_key(addon_id)] = pid
            page_lookup[norm_key(nice)] = pid
            for alias, target_id in (
                ("RWoM: Aether Trade & Guilds", "RWOM-Aether-Trade"),
                ("RWoM: Aether Appliances", "RWOM-Aether-Appliance"),
                ("RWoM: Aetheric Crystalloid", "RWOM-Aether-Crystalloid"),
                ("RWoM: Xenotype & Race Support", "RWOM-Race-Support"),
            ):
                if addon_id == target_id:
                    page_lookup[norm_key(alias)] = pid

    for d in deep_docs:
        pid = d["id"]
        page_lookup[norm_key(pid)] = pid
        page_lookup[norm_key(pid.split("/")[-1])] = pid

    pages_out_dir = DIST_DIR / "data" / "pages"
    pages_out_dir.mkdir(parents=True, exist_ok=True)

    deep_count = 0
    locale_files_written = 0

    def write_loc_page(pid: str, lang: str, payload: dict):
        nonlocal locale_files_written
        loc_out = pages_out_dir / lang / f"{pid}.json"
        loc_out.parent.mkdir(parents=True, exist_ok=True)
        loc_out.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        locale_files_written += 1

    # Pass 1: MD files (classes / spells / research upgraded to full 9-lang static JSONs; rest rendered cleanly)
    for p in md_files:
        rel = p.relative_to(WIKI_DIR).with_suffix("")
        pid = rel.as_posix()
        if pid in deep_by_id:
            continue
        raw = p.read_text(encoding="utf-8", errors="replace")
        section = classify_section(pid)

        # Upgraded 9-language Class pages (37)
        if pid in classes_full:
            cls = classes_full[pid]
            titles_map = {}
            en_payload = None
            en_snip = ""
            for lang in ALL_LANGS:
                t_l, h_l, toc_l, src_l, snip_l = render_class_locale(cls, lang, media_map, page_lookup, ui_terms, classes_i18n, abilities_full, ab_packs, labels, descs, class_prog_full, class_tips)
                titles_map[lang] = t_l
                payload = {"id": pid, "lang": lang, "title": t_l, "section": section, "html": h_l, "toc": toc_l, "sources": src_l, "localized": True, "bytes": len(h_l.encode("utf-8"))}
                write_loc_page(pid, lang, payload)
                if lang == "en":
                    en_payload = payload; en_snip = snip_l
            def_out = pages_out_dir / f"{pid}.json"
            def_out.parent.mkdir(parents=True, exist_ok=True)
            def_out.write_text(json.dumps(en_payload, ensure_ascii=False), encoding="utf-8")
            pages_meta.append({"id": pid, "title": titles_map["en"], "titles": titles_map, "section": section, "order": 1, "bytes": en_payload["bytes"], "localized": True, "langs": ALL_LANGS})
            search_index.append({"id": pid, "t": titles_map["en"], "tt": titles_map, "s": section, "d": en_snip, "deep": True})
            deep_count += 1
            continue

        # Upgraded 9-language Spell pages (326)
        if pid.startswith("RWoM/Spells/") and "{{Spell" in raw:
            titles_map = {}
            en_payload = None
            en_snip = ""
            for lang in ALL_LANGS:
                t_l, h_l, toc_l, src_l, snip_l = render_spell_locale(raw, pid, p.stem, lang, media_map, page_lookup, ui_terms, abilities_full, ab_packs, labels, descs)
                titles_map[lang] = t_l
                payload = {"id": pid, "lang": lang, "title": t_l, "section": section, "html": h_l, "toc": toc_l, "sources": src_l, "localized": True, "bytes": len(h_l.encode("utf-8"))}
                write_loc_page(pid, lang, payload)
                if lang == "en":
                    en_payload = payload; en_snip = snip_l
            def_out = pages_out_dir / f"{pid}.json"
            def_out.parent.mkdir(parents=True, exist_ok=True)
            def_out.write_text(json.dumps(en_payload, ensure_ascii=False), encoding="utf-8")
            pages_meta.append({"id": pid, "title": titles_map["en"], "titles": titles_map, "section": section, "order": 10, "bytes": en_payload["bytes"], "localized": True, "langs": ALL_LANGS})
            search_index.append({"id": pid, "t": titles_map["en"], "tt": titles_map, "s": section, "d": en_snip, "deep": True})
            deep_count += 1
            continue

        # Upgraded 9-language Research Project pages
        if pid.startswith("RWoM/Research/Projects/") and "{{Research" in raw:
            m_dn = re.search(r"<code>([A-Za-z0-9_]+)</code>", raw)
            r_dn = m_dn.group(1) if m_dn else ""
            if r_dn and r_dn in research_full:
                titles_map = {}
                en_payload = None
                en_snip = ""
                for lang in ALL_LANGS:
                    t_l, h_l, toc_l, src_l, snip_l = render_research_locale(raw, r_dn, research_full[r_dn], research_i18n.get(r_dn, {}), lang, media_map, page_lookup, ui_terms)
                    titles_map[lang] = t_l
                    payload = {"id": pid, "lang": lang, "title": t_l, "section": section, "html": h_l, "toc": toc_l, "sources": src_l, "localized": True, "bytes": len(h_l.encode("utf-8"))}
                    write_loc_page(pid, lang, payload)
                    if lang == "en":
                        en_payload = payload; en_snip = snip_l
                def_out = pages_out_dir / f"{pid}.json"
                def_out.parent.mkdir(parents=True, exist_ok=True)
                def_out.write_text(json.dumps(en_payload, ensure_ascii=False), encoding="utf-8")
                pages_meta.append({"id": pid, "title": titles_map["en"], "titles": titles_map, "section": section, "order": 20, "bytes": en_payload["bytes"], "localized": True, "langs": ALL_LANGS})
                search_index.append({"id": pid, "t": titles_map["en"], "tt": titles_map, "s": section, "d": en_snip, "deep": True})
                deep_count += 1
                continue

        # Legacy markdown page fallback (clean infobox rendering + auto defName hydration on client)
        meta_fields: dict[str, str] = {}
        if pid == "Templates/IMAGE_MANIFEST":
            body_html = f"<p>Raw manifest omitted from HTML render ({len(raw):,} bytes). See repository file <code>wiki/Templates/IMAGE_MANIFEST.md</code>.</p>"
            toc = []; title = "Image Manifest"; snippet = "Repository asset manifest (1,143+ PNG files)."; sources = []
        else:
            body_html, toc, meta_fields = render_wiki_body(raw, media_map, page_lookup, "en")
            m_src = re.search(r"<!--\s*sources:\s*(.+?)\s*-->", raw, re.S)
            sources = [s.strip() for s in re.split(r"[,;\n]+", m_src.group(1)) if s.strip()] if m_src else []
            m_h1 = re.search(r"^(?:=(?!=)\s*(.+?)\s*=(?!=)|#(?=#!|\s)\s*(.+?))\s*$", raw, re.M)
            if meta_fields.get("name"):
                title = html.unescape(meta_fields["name"]).strip()
            elif meta_fields.get("title"):
                title = html.unescape(meta_fields["title"]).strip()
            elif m_h1:
                title = html.unescape(re.sub(r"'''|''|<[^>]+>", "", (m_h1.group(1) or m_h1.group(2) or "").strip())).strip()
            else:
                title = p.stem.replace("_", " ")
            plain = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", body_html))).strip()
            snippet = plain[:180]

        titles_map = {}
        dn_cand = meta_fields.get("defName") or ""
        if dn_cand and dn_cand in labels:
            titles_map = {k: cap_first(v) for k, v in labels[dn_cand].items()}
            if "en" not in titles_map:
                titles_map["en"] = title

        out_file = pages_out_dir / f"{pid}.json"
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(json.dumps({
            "id": pid, "title": title, "titles": titles_map, "section": section,
            "html": body_html, "toc": toc, "sources": sources, "localized": False,
            "bytes": len(raw.encode("utf-8")),
        }, ensure_ascii=False), encoding="utf-8")

        meta_entry = {"id": pid, "title": title, "section": section, "bytes": len(raw.encode("utf-8")), "localized": False}
        if titles_map:
            meta_entry["titles"] = titles_map
        pages_meta.append(meta_entry)
        if section != "Templates" or pid == "Templates/README":
            s_entry = {"id": pid, "t": title, "s": section, "d": snippet}
            if titles_map:
                s_entry["tt"] = titles_map
            search_index.append(s_entry)

    # Pass 2: Deep 9-language content JSON files
    for d in deep_docs:
        pid = d["id"]
        section = d.get("section") or classify_section(pid)
        order = d.get("sidebarOrder", 99)
        sources = list(d.get("sources", []))
        content_file = d.get("_file")
        if content_file:
            sources.insert(0, {"label": f"RWoM-Wiki/{content_file}", "url": f"https://github.com/kelnmaari/RWoM-Wiki/blob/main/{content_file}"})
        locales: dict = d.get("locales", {})
        titles_map: dict[str, str] = {}
        en_payload = None
        total_bytes = 0

        for lang, ldata in locales.items():
            ltitle = ldata["title"]
            titles_map[lang] = ltitle
            body_md = ldata["body"]
            body_html, toc, _ = render_wiki_body(body_md, media_map, page_lookup, lang)
            total_bytes = max(total_bytes, len(body_md.encode("utf-8")))
            payload = {"id": pid, "lang": lang, "title": ltitle, "section": section, "html": body_html, "toc": toc, "sources": sources, "localized": True, "bytes": len(body_md.encode("utf-8"))}
            write_loc_page(pid, lang, payload)
            if lang == "en":
                en_payload = payload

        if en_payload is None and locales:
            en_payload = json.loads((pages_out_dir / next(iter(locales)) / f"{pid}.json").read_text(encoding="utf-8"))
        if en_payload is not None:
            def_out = pages_out_dir / f"{pid}.json"
            def_out.parent.mkdir(parents=True, exist_ok=True)
            def_out.write_text(json.dumps(en_payload, ensure_ascii=False), encoding="utf-8")

        en_title = titles_map.get("en") or next(iter(titles_map.values()), pid.split("/")[-1])
        en_snippet = locales.get("en", {}).get("snippet") or ""
        if not en_snippet and en_payload:
            en_snippet = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", en_payload["html"]))).strip()[:200]

        pages_meta.append({"id": pid, "title": en_title, "titles": titles_map, "section": section, "order": order, "bytes": total_bytes, "localized": True, "langs": sorted(locales.keys())})
        search_index.append({"id": pid, "t": en_title, "tt": titles_map, "s": section, "d": en_snippet, "deep": True})
        deep_count += 1

    pages_meta.sort(key=lambda m: (m.get("section", ""), m.get("order", 99), m.get("title", "").lower()))

    for jf in ("ecosystem.json", "bestiary.json", "labels.json", "items_db.json"):
        src = DATA_DIR / jf
        if src.exists():
            shutil.copy2(src, DIST_DIR / "data" / jf)

    item_descs_src = DATA_DIR / "item_descs"
    if item_descs_src.exists():
        item_descs_dst = DIST_DIR / "data" / "item_descs"
        item_descs_dst.mkdir(parents=True, exist_ok=True)
        for fp in item_descs_src.glob("*.json"):
            shutil.copy2(fp, item_descs_dst / fp.name)

    (DIST_DIR / "data" / "pages_meta.json").write_text(json.dumps(pages_meta, ensure_ascii=False), encoding="utf-8")
    (DIST_DIR / "data" / "search_index.json").write_text(json.dumps(search_index, ensure_ascii=False), encoding="utf-8")

    for name in ("style.css", "app.js", "i18n.js"):
        src = ASSETS_DIR / name
        if src.exists():
            shutil.copy2(src, DIST_DIR / "assets" / name)
    shutil.copy2(ASSETS_DIR / "index.html", DIST_DIR / "index.html")

    print(
        f"Built RWoM-Wiki dist/: {len(pages_meta)} pages "
        f"({deep_count} fully 9-lang localized, {locale_files_written} static locale JSON files), "
        f"{len(search_index)} searchable entries."
    )


if __name__ == "__main__":
    main()
