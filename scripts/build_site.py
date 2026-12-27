# -*- coding: utf-8 -*-
r"""
Static site builder for RWoM-Wiki (zero external Python dependencies).
Reads:
  - D:\golang\RWoM\RWoM-Wiki\wiki\**\*.md (+ all PNG images)
  - D:\golang\RWoM\RWoM-Wiki\content\**\*.json (localized 9-language deep articles)
  - D:\golang\RWoM\RWoM-Wiki\data\ecosystem.json
  - D:\golang\RWoM\RWoM-Wiki\data\bestiary.json
  - D:\golang\RWoM\RWoM-Wiki\data\labels.json
  - D:\golang\RWoM\RWoM-Wiki\public\*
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
PUBLIC_DIR = ROOT / "public"
ASSETS_DIR = ROOT / "assets"
DIST_DIR = ROOT / "dist"

INFO_LABELS = {
    "name": "Name",
    "title": "Title",
    "type": "Type",
    "role": "Role",
    "resource": "Resource",
    "trait": "Trait",
    "abilities": "Abilities",
    "progression": "Progression",
    "cost": "Cost",
    "cooldown": "Cooldown",
    "range": "Range",
    "value": "Value",
    "packageId": "Package ID",
    "version": "Version",
    "gameVersion": "Game",
    "requires": "Requires",
    "workshop": "Workshop",
    "github": "GitHub",
    "techLevel": "Tech Level",
    "baseCost": "Base Cost",
    "prereq": "Prerequisites",
    "damage": "Damage",
    "armorPen": "Armor Pen",
    "burst": "Burst",
    "rpm": "RPM",
    "dps": "DPS",
    "mass": "Mass",
    "craft": "Craft",
}


def norm_key(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", name.lower()).strip()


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
    """Copy all wiki PNGs into dist/media/ and return lowercase filename -> relative URL map."""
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
    """Convert MediaWiki + Markdown inline markup to safe HTML."""
    code_tokens: list[str] = []

    def stash_code(m):
        code_tokens.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00CODE{len(code_tokens) - 1}\x00"

    text = clean_pawn_tokens(text)
    text = re.sub(r"<code>(.*?)</code>", stash_code, text, flags=re.S | re.I)
    text = re.sub(r"`([^`]+)`", stash_code, text)

    # Preserve safe <br/> / <br> line breaks from legacy MediaWiki tables
    text = re.sub(r"<br\s*/?>", "\x00BR\x00", text, flags=re.I)

    text = text.replace("&amp;", "&")
    text = html.escape(text, quote=False)

    # [[File:name.png|...]]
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

    # External MediaWiki links [https://... Label]
    def repl_ext(m):
        url, label = m.group(1), m.group(2).strip()
        return f'<a href="{html.escape(url)}" target="_blank" rel="noopener">{label}</a>'

    text = re.sub(r"\[(https?://[^\s\]]+)\s+([^\]]+)\]", repl_ext, text)
    # Markdown links [Label](https://...)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        lambda m: f'<a href="{html.escape(m.group(2))}" target="_blank" rel="noopener">{m.group(1)}</a>',
        text,
    )

    # Internal [[Target|Label]] or [[Target]]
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

    # Strip leftover simple MediaWiki templates
    text = re.sub(r"\{\{[^{}]*\}\}", "", text)

    # Bold / italic (MediaWiki & Markdown)
    text = re.sub(r"'''(.+?)'''", r"<strong>\1</strong>", text)
    text = re.sub(r"''(.+?)''", r"<em>\1</em>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", text)

    text = text.replace("\x00BR\x00", "<br/>")
    for i, tok in enumerate(code_tokens):
        text = text.replace(f"\x00CODE{i}\x00", tok)
    return text


def render_template_block(
    tpl_name: str,
    tpl_lines: list[str],
    media_map: dict[str, str],
    page_lookup: dict[str, str],
    lang: str,
) -> tuple[str, dict[str, str]]:
    """Convert a multi-line MediaWiki {{Template | k = v }} block into clean HTML."""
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
        body = fields.get("body", "").strip()
        body = re.sub(r"</?(?:span|div)[^>]*>", "", body).strip()
        hdr_html = f"<strong>{parse_inline(hdr, media_map, page_lookup, lang)}</strong><br/>" if hdr else ""
        return f'<div class="callout callout-note">{hdr_html}{parse_inline(body, media_map, page_lookup, lang)}</div>', fields

    # Infobox-style card for Class, Spell, Research, Infobox Addon, Infobox item, etc.
    img_html = ""
    img_raw = fields.get("image", "").strip()
    if img_raw:
        if img_raw.startswith("[[File:"):
            fn_m = re.match(r"^\[\[File:([^\]|]+)", img_raw, re.I)
            fn = fn_m.group(1).strip() if fn_m else ""
        else:
            fn = img_raw
        url = media_map.get(fn.lower()) or media_map.get(fn.lower().replace(" ", "_"))
        if url:
            img_html = f'<img class="infobox-img" src="{url}" alt="{html.escape(fields.get("name") or fields.get("title") or tpl_name)}" loading="lazy" />'

    title = fields.get("name") or fields.get("title") or ""
    title = html.unescape(title).strip()
    rows = []
    for k, v in fields.items():
        if k in ("image", "name", "title") or not v or v == "—":
            continue
        val_disp = html.unescape(v).strip()
        if k in ("workshop", "github") and val_disp.startswith("http"):
            val_html = f'<a href="{html.escape(val_disp)}" target="_blank" rel="noopener">↗ {html.escape(k.capitalize())}</a>'
        elif k == "trait" or (k == "defName") or re.match(r"^TM_[A-Za-z0-9_]+$", val_disp):
            val_html = f"<code>{html.escape(val_disp)}</code>"
        else:
            val_html = parse_inline(val_disp, media_map, page_lookup, lang)
        lbl = INFO_LABELS.get(k, k.replace("_", " ").capitalize())
        rows.append(f'<div class="infobox-row"><span class="infobox-k">{html.escape(lbl)}</span><span class="infobox-v">{val_html}</span></div>')

    hdr_block = f'<div class="infobox-title">{html.escape(title)}<span class="badge">{html.escape(tpl_name)}</span></div>' if title else ""
    card = (
        f'<div class="infobox-card">'
        f'{img_html}'
        f'<div class="infobox-body">{hdr_block}<div class="infobox-grid">{"".join(rows)}</div></div>'
        f'</div>'
    )
    return card, fields


def render_wiki_body(
    raw: str,
    media_map: dict[str, str],
    page_lookup: dict[str, str],
    lang: str = "en",
) -> tuple[str, list[dict], dict[str, str]]:
    """Convert a MediaWiki/Markdown document into HTML + heading TOC + primary infobox metadata."""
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
        tds = []
        for is_hdr, content in current_row_cells:
            tag = "th" if is_hdr else "td"
            tds.append(f"<{tag}>{parse_inline(content.strip(), media_map, page_lookup, lang)}</{tag}>")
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

    cleaned_lines = []
    for ln in lines:
        s = ln.strip()
        if s.startswith("<mainpage-") or re.match(r"^\[\[Category:[^\]]+\]\]$", s, re.I):
            continue
        cleaned_lines.append(ln)

    for ln in cleaned_lines:
        s = ln.strip()

        # Multi-line MediaWiki template {{Name ... }}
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
            close_list()
            close_md_table()
            close_mw_table()
            close_callout()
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

        # Fenced code blocks
        if s.startswith("```"):
            close_list()
            close_md_table()
            close_callout()
            if not in_code:
                in_code = True
                code_lang = s[3:].strip()
                code_buf = []
            else:
                cls = f' class="formula-block lang-{html.escape(code_lang)}"' if code_lang else ' class="formula-block"'
                out.append(f"<pre{cls}><code>{html.escape(chr(10).join(code_buf))}</code></pre>")
                in_code = False
                code_lang = ""
                code_buf = []
            continue
        if in_code:
            code_buf.append(ln)
            continue

        # Blockquotes / GitHub-style callouts
        if s.startswith(">"):
            close_list()
            close_md_table()
            body_q = s[1:].strip()
            cm = re.match(r"^\[!(NOTE|TIP|WARNING|CAUTION|IMPORTANT)\]\s*(.*)$", body_q, re.I)
            if cm and not in_callout:
                in_callout = True
                kind = cm.group(1).lower()
                callout_kind = "warn" if kind in ("warning", "caution") else ("tip" if kind == "tip" else "note")
                callout_buf = []
                if cm.group(2):
                    callout_buf.append(cm.group(2))
            elif cm and in_callout:
                close_callout()
                in_callout = True
                kind = cm.group(1).lower()
                callout_kind = "warn" if kind in ("warning", "caution") else ("tip" if kind == "tip" else "note")
                callout_buf = []
                if cm.group(2):
                    callout_buf.append(cm.group(2))
            else:
                if not in_callout:
                    in_callout = True
                    callout_kind = "note"
                    callout_buf = []
                callout_buf.append(body_q)
            continue
        elif in_callout:
            close_callout()

        # Markdown pipe table
        if s.startswith("|") and s.endswith("|") and "|" in s[1:-1]:
            close_list()
            inner = s[1:-1]
            if re.match(r"^[\s|:\-]+$", inner):
                in_md_table = True
                continue
            cols = [c for c in inner.split("|")]
            md_table_rows.append(cols)
            in_md_table = True
            continue
        elif in_md_table:
            close_md_table()

        # MediaWiki table start/end
        if s.startswith("{|"):
            close_list()
            in_mw_table = True
            table_rows = []
            current_row_cells = []
            continue
        if in_mw_table:
            if s.startswith("|}"):
                close_mw_table()
                continue
            if s.startswith("|-"):
                flush_mw_table_row()
                continue
            if s.startswith("!"):
                row_txt = s[1:].strip()
                for cell in row_txt.split("!!"):
                    current_row_cells.append(
                        (True, cell.split("|", 1)[-1] if re.match(r"^[a-z\-]+\s*=", cell.strip(), re.I) else cell)
                    )
                continue
            if s.startswith("|"):
                row_txt = s[1:].strip()
                for cell in row_txt.split("||"):
                    current_row_cells.append((False, cell))
                continue
            if current_row_cells and s:
                is_h, prev = current_row_cells[-1]
                current_row_cells[-1] = (is_h, prev + " " + s)
            continue

        # MediaWiki / Markdown headings
        mw_h = re.match(r"^(={1,4})\s*(.+?)\s*\1$", s)
        md_h = re.match(r"^(#{1,4})\s+(.+)$", s)
        if mw_h or md_h:
            close_list()
            level = len((mw_h or md_h).group(1))
            title_txt = (mw_h or md_h).group(2).strip()
            ascii_slug = re.sub(r"[^a-z0-9]+", "-", title_txt.lower()).strip("-")
            slug = f"{ascii_slug}-{len(toc)}" if ascii_slug else f"sec-{len(toc)}"
            if level >= 2:
                plain_t = html.unescape(re.sub(r"<[^>]+>|`|\*\*", "", title_txt)).strip()
                toc.append({"level": level, "title": plain_t, "id": slug})
            out.append(f'<h{min(4, level)} id="{slug}">{parse_inline(title_txt, media_map, page_lookup, lang)}</h{min(4, level)}>')
            continue

        # Bullet lists (*, **, -,  - )
        lm = re.match(r"^(\*{1,2}|-)\s+(.+)$", s)
        om = re.match(r"^(\d+)\.\s+(.+)$", s)
        if lm:
            if in_list and list_tag != "ul":
                close_list()
            if not in_list:
                list_tag = "ul"
                out.append("<ul>")
                in_list = True
            is_sub = lm.group(1) == "**" or (ln.startswith("  ") and not lm.group(1).startswith("*"))
            sub_cls = ' class="sub-item"' if is_sub else ""
            out.append(f"<li{sub_cls}>{parse_inline(lm.group(2), media_map, page_lookup, lang)}</li>")
            continue
        elif om:
            if in_list and list_tag != "ol":
                close_list()
            if not in_list:
                list_tag = "ol"
                out.append("<ol>")
                in_list = True
            out.append(f"<li>{parse_inline(om.group(2), media_map, page_lookup, lang)}</li>")
            continue
        else:
            close_list()

        if not s:
            continue
        if s == "---":
            out.append("<hr/>")
            continue
        if s.startswith("{{") and s.endswith("}}"):
            continue
        if s.startswith("<span") or s.startswith("<div") or s.startswith("</div>"):
            inner = re.sub(r"</?(?:span|div)[^>]*>", "", s).strip()
            if inner:
                out.append(f"<p>{parse_inline(inner, media_map, page_lookup, lang)}</p>")
            continue
        if s.startswith("[[File:") and s.endswith("]]"):
            out.append(f'<figure class="wiki-figure">{parse_inline(s, media_map, page_lookup, lang)}</figure>')
            continue

        out.append(f"<p>{parse_inline(s, media_map, page_lookup, lang)}</p>")

    close_list()
    close_md_table()
    close_mw_table()
    close_callout()
    if in_code and code_buf:
        out.append(f'<pre class="formula-block"><code>{html.escape(chr(10).join(code_buf))}</code></pre>')
    return "\n".join(out), toc, meta_fields


def classify_section(rel_posix: str) -> str:
    if rel_posix.startswith("Addons/"):
        return "Addons"
    if rel_posix.startswith("Core/"):
        return "Core"
    if rel_posix.startswith("Integrations/"):
        return "Integrations"
    if rel_posix.startswith("Templates/"):
        return "Templates"
    if rel_posix.startswith("RWoM/Systems/"):
        return "Systems"
    if rel_posix.startswith("RWoM/Classes/"):
        return "Classes"
    if rel_posix.startswith("RWoM/Spells/"):
        return "Spells & Skills"
    if rel_posix.startswith("RWoM/World_and_Factions/"):
        return "World & Factions"
    if rel_posix.startswith("RWoM/"):
        return "RWoM Core"
    return "General"


def load_deep_content() -> list[dict]:
    if not CONTENT_DIR.exists():
        return []
    docs = []
    for jf in sorted(CONTENT_DIR.rglob("*.json")):
        data = json.loads(jf.read_text(encoding="utf-8"))
        data["_file"] = jf.relative_to(ROOT).as_posix()
        docs.append(data)
    return docs


def resolve_legacy_title_map(raw_fields: dict[str, str], stem: str, labels: dict[str, dict[str, str]]) -> dict[str, str]:
    """Try to resolve localized titles for legacy class/spell/item pages from labels.json."""
    candidates = []
    trait = raw_fields.get("trait", "").strip()
    if trait:
        candidates.append(trait)
        if trait.startswith("TM_"):
            candidates.append("TM_Discipline" + trait[3:])
    clean_stem = re.sub(r"[^A-Za-z0-9]", "", stem)
    if clean_stem:
        candidates.extend([
            f"TM_Discipline{clean_stem}",
            f"TM_{clean_stem}",
            f"TM_{stem}",
        ])
    for cand in candidates:
        entry = labels.get(cand)
        if entry and len(entry) > 1:
            return {k: v[:1].upper() + v[1:] if v and v[0].islower() else v for k, v in entry.items()}
    return {}


def main():
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    (DIST_DIR / "data").mkdir(parents=True, exist_ok=True)
    (DIST_DIR / "assets").mkdir(parents=True, exist_ok=True)
    (DIST_DIR / ".nojekyll").write_text("", encoding="utf-8")

    copy_public()
    media_map = build_media_map()
    print(f"Indexed {len(media_map)} media keys.")

    labels_path = DATA_DIR / "labels.json"
    labels = json.loads(labels_path.read_text(encoding="utf-8")) if labels_path.exists() else {}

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
            if addon_id == "RWOM-Aether-Trade":
                page_lookup[norm_key("RWoM: Aether Trade & Guilds")] = pid
            if addon_id == "RWOM-Aether-Appliance":
                page_lookup[norm_key("RWoM: Aether Appliances")] = pid
            if addon_id == "RWOM-Aether-Crystalloid":
                page_lookup[norm_key("RWoM: Aetheric Crystalloid")] = pid
            if addon_id == "RWOM-Race-Support":
                page_lookup[norm_key("RWoM: Xenotype & Race Support")] = pid

    for d in deep_docs:
        pid = d["id"]
        page_lookup[norm_key(pid)] = pid
        page_lookup[norm_key(pid.split("/")[-1])] = pid

    pages_out_dir = DIST_DIR / "data" / "pages"
    pages_out_dir.mkdir(parents=True, exist_ok=True)

    # Render legacy markdown pages (skipping those replaced by deep 9-lang content)
    for p in md_files:
        rel = p.relative_to(WIKI_DIR).with_suffix("")
        pid = rel.as_posix()
        if pid in deep_by_id:
            continue
        raw = p.read_text(encoding="utf-8", errors="replace")
        meta_fields: dict[str, str] = {}
        if pid == "Templates/IMAGE_MANIFEST":
            body_html = f"<p>Raw manifest omitted from HTML render ({len(raw):,} bytes). See repository file <code>wiki/Templates/IMAGE_MANIFEST.md</code>.</p>"
            toc = []
            title = "Image Manifest"
            snippet = "Repository asset manifest (1,143+ PNG files)."
            sources = []
        else:
            body_html, toc, meta_fields = render_wiki_body(raw, media_map, page_lookup, "en")
            m_src = re.search(r"<!--\s*sources:\s*(.+?)\s*-->", raw, re.S)
            sources = [s.strip() for s in re.split(r"[,;\n]+", m_src.group(1)) if s.strip()] if m_src else []
            # Strict H1 only — never match == H2 headings!
            m_h1 = re.search(r"^(?:=(?!=)\s*(.+?)\s*=(?!=)|#(?=#!|\s)\s*(.+?))\s*$", raw, re.M)
            if meta_fields.get("name"):
                title = html.unescape(meta_fields["name"]).strip()
            elif meta_fields.get("title"):
                title = html.unescape(meta_fields["title"]).strip()
            elif m_h1:
                grp = (m_h1.group(1) or m_h1.group(2) or "").strip()
                title = html.unescape(re.sub(r"'''|''|<[^>]+>", "", grp)).strip()
            else:
                title = p.stem.replace("_", " ")
            plain = re.sub(r"<[^>]+>", " ", body_html)
            plain = re.sub(r"\s+", " ", html.unescape(plain)).strip()
            snippet = plain[:180]

        section = classify_section(pid)
        titles_map = resolve_legacy_title_map(meta_fields, p.stem, labels)
        if titles_map and "en" not in titles_map:
            titles_map["en"] = title

        out_file = pages_out_dir / f"{pid}.json"
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(
            json.dumps(
                {
                    "id": pid,
                    "title": title,
                    "titles": titles_map,
                    "section": section,
                    "html": body_html,
                    "toc": toc,
                    "sources": sources,
                    "localized": False,
                    "bytes": len(raw.encode("utf-8")),
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        meta_entry = {
            "id": pid,
            "title": title,
            "section": section,
            "bytes": len(raw.encode("utf-8")),
            "localized": False,
        }
        if titles_map:
            meta_entry["titles"] = titles_map
        pages_meta.append(meta_entry)
        if section != "Templates" or pid == "Templates/README":
            s_entry = {"id": pid, "t": title, "s": section, "d": snippet}
            if titles_map:
                s_entry["tt"] = titles_map
            search_index.append(s_entry)

    # Render deep 9-language content JSON files
    deep_count = 0
    locale_files_written = 0
    for d in deep_docs:
        pid = d["id"]
        section = d.get("section") or classify_section(pid)
        order = d.get("sidebarOrder", 99)
        sources = list(d.get("sources", []))
        content_file = d.get("_file")
        if content_file:
            sources.insert(
                0,
                {
                    "label": f"RWoM-Wiki/{content_file}",
                    "url": f"https://github.com/kelnmaari/RWoM-Wiki/blob/main/{content_file}",
                },
            )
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
            payload = {
                "id": pid,
                "lang": lang,
                "title": ltitle,
                "section": section,
                "html": body_html,
                "toc": toc,
                "sources": sources,
                "localized": True,
                "bytes": len(body_md.encode("utf-8")),
            }
            loc_out = pages_out_dir / lang / f"{pid}.json"
            loc_out.parent.mkdir(parents=True, exist_ok=True)
            loc_out.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            locale_files_written += 1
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
            plain = re.sub(r"<[^>]+>", " ", en_payload["html"])
            en_snippet = re.sub(r"\s+", " ", html.unescape(plain)).strip()[:200]

        meta_entry = {
            "id": pid,
            "title": en_title,
            "titles": titles_map,
            "section": section,
            "order": order,
            "bytes": total_bytes,
            "localized": True,
            "langs": sorted(locales.keys()),
        }
        pages_meta.append(meta_entry)

        search_index.append({
            "id": pid,
            "t": en_title,
            "tt": titles_map,
            "s": section,
            "d": en_snippet,
            "deep": True,
        })
        deep_count += 1

    pages_meta.sort(key=lambda m: (m.get("section", ""), m.get("order", 99), m.get("title", "").lower()))

    for jf in ("ecosystem.json", "bestiary.json", "labels.json"):
        src = DATA_DIR / jf
        if src.exists():
            shutil.copy2(src, DIST_DIR / "data" / jf)

    (DIST_DIR / "data" / "pages_meta.json").write_text(
        json.dumps(pages_meta, ensure_ascii=False), encoding="utf-8"
    )
    (DIST_DIR / "data" / "search_index.json").write_text(
        json.dumps(search_index, ensure_ascii=False), encoding="utf-8"
    )

    for name in ("style.css", "app.js", "i18n.js"):
        src = ASSETS_DIR / name
        if src.exists():
            shutil.copy2(src, DIST_DIR / "assets" / name)
    shutil.copy2(ASSETS_DIR / "index.html", DIST_DIR / "index.html")

    print(
        f"Built RWoM-Wiki dist/: {len(pages_meta)} pages "
        f"({deep_count} deep 9-lang guides, {locale_files_written} localized JSON files), "
        f"{len(search_index)} searchable entries."
    )


if __name__ == "__main__":
    main()
