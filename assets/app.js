(function () {
  const state = {
    lang: "en",
    ecosystem: null,
    bestiary: null,
    labels: {},
    itemsDb: {},
    itemDescsCache: new Map(),
    pagesMeta: [],
    searchIndex: [],
    pageCache: new Map(),
    bfAffinity: "All",
    bfRepro: "All",
    bfQuery: "",
    ifKind: "All",
    ifMod: "All",
    ifQuery: "",
    ifOnlyRecipes: false,
    addonCatTab: "All",
    sidebarOpen: {
      core: true,
      systems: true,
      catalogs: true,
      addons: true,
      world: false,
      classes: false
    }
  };

  const t = (k) => (window.RWOM_UI[state.lang] && window.RWOM_UI[state.lang][k]) || window.RWOM_UI.en[k] || k;
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  function capFirst(s) {
    if (!s) return s;
    const ch = s.charAt(0);
    return ch === ch.toLowerCase() ? ch.toUpperCase() + s.slice(1) : s;
  }

  function defLabel(defName, lang = state.lang) {
    const entry = state.labels && state.labels[defName];
    if (entry) {
      const raw = entry[lang] || entry.en || "";
      if (raw) return capFirst(raw);
    }
    const it = state.itemsDb && state.itemsDb[defName];
    if (it && it.l && it.l !== defName) return capFirst(it.l);
    return "";
  }

  async function ensureItemDescs(lang = state.lang) {
    if (state.itemDescsCache.has(lang)) return state.itemDescsCache.get(lang);
    try {
      const d = await fetch(`data/item_descs/${lang}.json`).then((r) => (r.ok ? r.json() : {}));
      state.itemDescsCache.set(lang, d);
      if (lang !== "en" && !state.itemDescsCache.has("en")) {
        const en = await fetch(`data/item_descs/en.json`).then((r) => (r.ok ? r.json() : {}));
        state.itemDescsCache.set("en", en);
      }
      return d;
    } catch {
      return {};
    }
  }

  function itemDesc(dn, lang = state.lang) {
    const d = state.itemDescsCache.get(lang);
    if (d && d[dn]) return d[dn];
    const en = state.itemDescsCache.get("en");
    if (en && en[dn]) return en[dn];
    return "";
  }

  function itemIconHtml(dn, cls = "mini-ico") {
    const it = state.itemsDb && state.itemsDb[dn];
    if (!it || !it.i) return "";
    return `<img class="${cls}" src="${esc(it.i)}" alt="" loading="lazy" />`;
  }

  function ingChipHtml(dn, qty, isCat = false) {
    const lbl = isCat ? dn : (defLabel(dn) || dn);
    const it = !isCat && state.itemsDb && state.itemsDb[dn];
    const ico = it && it.i ? `<img src="${esc(it.i)}" alt="" loading="lazy" />` : "";
    const qtyHtml = qty !== undefined && qty !== null && qty !== "" ? `<span class="ing-qty">×${esc(qty)}</span>` : "";
    if (it) {
      return `<a class="ing-chip" href="#/${state.lang}/item/${encodeURIComponent(dn)}" title="${esc(dn)}">${ico}<span>${esc(lbl)}</span>${qtyHtml}</a>`;
    }
    return `<span class="ing-chip" title="${esc(dn)}">${ico}<span>${esc(lbl)}</span>${qtyHtml}</span>`;
  }

  function renderRecipeCard(rec) {
    const cleanId = rec.recipe.replace(/^(Build|Make):/, "");
    const recName = defLabel(rec.recipe) || defLabel(cleanId) || rec.label || cleanId;
    const ings = (rec.ingredients || []).map((ig) => {
      if (ig.defs && ig.defs.length) {
        return ig.defs.slice(0, 3).map((d) => ingChipHtml(d, ig.count)).join(" / ");
      }
      if (ig.cats && ig.cats.length) {
        return ingChipHtml(ig.cats[0], ig.count, true);
      }
      return "";
    }).join("");
    const prods = Object.entries(rec.products || {}).map(([pd, pq]) => ingChipHtml(pd, pq)).join("");
    const benches = (rec.workbenches || []).map((w) => defLabel(w) || w).join(", ");
    const res = (rec.research || []).map((r) => defLabel(r) || r).join(", ");
    const kindLbl = rec.kind === "build" ? t("k_Building") : rec.kind === "craft" ? t("k_Item") : t("k_RecipeDef");
    return `
      <div class="recipe-card">
        <div class="recipe-head">
          <span>${esc(capFirst(recName))}</span>
          <span class="badge">${esc(kindLbl)}</span>
        </div>
        <div class="recipe-flow">
          ${ings}
          <span class="recipe-arrow">→</span>
          ${prods}
        </div>
        <div class="recipe-meta">
          ${benches ? `<span><b>${esc(t("workbenches"))}:</b> ${esc(benches)}</span>` : ""}
          ${res ? `<span><b>${esc(t("research_req"))}:</b> ${esc(res)}</span>` : ""}
          ${rec.workAmount ? `<span><b>${esc(t("work_amt"))}:</b> ${esc(rec.workAmount)}</span>` : ""}
        </div>
      </div>`;
  }

  function hydrateDefLabels(rootEl) {
    if (!rootEl || !state.labels) return;
    rootEl.querySelectorAll("code").forEach((el) => {
      if (el.closest("pre") || el.classList.contains("def-sub") || el.hasAttribute("data-no-hydrate")) return;
      const raw = (el.textContent || "").trim();
      if (!raw || raw.length > 80 || /\s/.test(raw)) return;
      const lbl = defLabel(raw, state.lang);
      const it = state.itemsDb && state.itemsDb[raw];
      if (!lbl && !it) return;
      const dispLbl = lbl || raw;
      const ico = it && it.i ? `<img class="mini-ico" src="${esc(it.i)}" alt="" loading="lazy" />` : "";
      const td = el.closest("td, th");
      const table = el.closest("table");
      const colIdx = td ? td.cellIndex : -1;
      const thTxt = (table && colIdx >= 0 && table.rows[0] && table.rows[0].cells[colIdx])
        ? (table.rows[0].cells[colIdx].textContent || "").toLowerCase()
        : "";
      if (td && td.tagName === "TD" && thTxt.includes("defname")) {
        if (it) {
          const a = document.createElement("a");
          a.className = "def-link";
          a.href = `#/${state.lang}/item/${encodeURIComponent(raw)}`;
          a.innerHTML = `${ico}<code>${esc(raw)}</code>`;
          el.replaceWith(a);
        }
        return;
      }
      const isSoleCell = td && td.children.length === 1 && td.textContent.trim() === raw;
      if (isSoleCell) {
        const wrap = document.createElement("span");
        wrap.className = "def-localized";
        const namePart = it
          ? `<a class="def-link" href="#/${state.lang}/item/${encodeURIComponent(raw)}">${ico}<strong>${esc(dispLbl)}</strong></a>`
          : `<strong>${esc(dispLbl)}</strong>`;
        wrap.innerHTML = `${namePart}<code class="def-sub">${esc(raw)}</code>`;
        el.replaceWith(wrap);
      } else if (it) {
        const a = document.createElement("a");
        a.className = "def-link";
        a.href = `#/${state.lang}/item/${encodeURIComponent(raw)}`;
        a.title = raw;
        a.innerHTML = `${ico}${esc(dispLbl)}`;
        el.replaceWith(a);
      } else {
        const sp = document.createElement("span");
        sp.className = "def-inline";
        sp.title = raw;
        sp.textContent = dispLbl;
        el.replaceWith(sp);
      }
    });
  }

  function renderSourcesFooter(items) {
    if (!items || !items.length) return "";
    const pills = items.map((it) => {
      const url = typeof it === "string" ? it : it.url;
      const label = typeof it === "string" ? it.replace(/^https:\/\/github\.com\/kelnmaari\/[^/]+\/blob\/main\//, "") : it.label;
      return `<a class="source-pill" href="${esc(url)}" target="_blank" rel="noopener">↗ ${esc(label)}</a>`;
    }).join("");
    return `<footer class="sources-footer"><h4>${esc(t("data_sources"))}</h4><div class="sources-list">${pills}</div></footer>`;
  }

  function parseRoute() {
    const raw = (location.hash || "#/en/home").replace(/^#\/?/, "");
    const parts = raw.split("/");
    const valid = window.RWOM_LANGS.some((l) => l.code === parts[0]);
    if (valid) {
      state.lang = parts[0];
      return { lang: state.lang, view: parts[1] || "home", rest: decodeURIComponent(parts.slice(2).join("/")) };
    }
    return { lang: state.lang, view: parts[0] || "home", rest: decodeURIComponent(parts.slice(1).join("/")) };
  }

  function go(view, rest = "") {
    location.hash = `#/${state.lang}/${view}${rest ? "/" + rest : ""}`;
  }

  function activeTopSection(r) {
    if (r.view === "home") return "home";
    if (r.view === "items" || r.view === "item") return "items";
    if (r.view === "addons" || r.view === "addon") return "addons";
    if (r.view === "bestiary") return "bestiary";
    if (r.view === "calculator") return "calculator";
    if (r.view === "page") {
      if (r.rest.startsWith("RWoM/Systems/")) return "systems";
      if (r.rest.startsWith("Addons/")) return "addons";
      if (r.rest.startsWith("RWoM/Classes/") || r.rest.startsWith("RWoM/Spells/")) return "classes";
      if (r.rest.startsWith("RWoM/World_and_Factions/") || r.rest.startsWith("Core/") || r.rest.startsWith("Integrations/")) return "world";
      if (r.rest.startsWith("RWoM/Buildings/") || r.rest.startsWith("RWoM/Equipment_and_Items/") || r.rest.startsWith("RWoM/Golems/") || r.rest.startsWith("RWoM/Research/")) return "items";
    }
    return "home";
  }

  function updateChrome(activeRoute) {
    const sel = document.getElementById("lang-select");
    if (sel.value !== state.lang) sel.value = state.lang;
    document.getElementById("search-label").textContent = t("search_btn");
    document.getElementById("search-input").placeholder = t("search_ph");
    const navMap = {
      home: [t("nav_home"), `#/${state.lang}/home`],
      systems: [t("nav_systems"), `#/${state.lang}/page/RWoM/Systems/Aether_Flow`],
      items: [t("nav_items"), `#/${state.lang}/items`],
      addons: [t("nav_addons"), `#/${state.lang}/addons`],
      bestiary: [t("nav_bestiary"), `#/${state.lang}/bestiary`],
      classes: [t("nav_classes"), `#/${state.lang}/page/RWoM/Classes/Classes_Index`],
      world: [t("nav_world"), `#/${state.lang}/page/RWoM/World_and_Factions/Factions_and_Enemies`],
      calculator: [t("nav_calc"), `#/${state.lang}/calculator`]
    };
    const topActive = activeTopSection(activeRoute);
    document.querySelectorAll("#topnav a").forEach((a) => {
      const k = a.dataset.nav;
      if (!navMap[k]) return;
      a.textContent = navMap[k][0];
      a.href = navMap[k][1];
      a.classList.toggle("active", k === topActive);
    });
  }

  function renderSidebar(activeRoute) {
    const sb = document.getElementById("sidebar");
    const prevScroll = sb.scrollTop;
    const sec = activeTopSection(activeRoute);
    const addons = state.ecosystem?.addons || [];
    const bySec = (s) => state.pagesMeta.filter((p) => p.section === s);
    const metaById = Object.fromEntries(state.pagesMeta.map((p) => [p.id, p]));
    const hdr = (txt) => `<div class="sb-section-title">${esc(txt)}</div>`;

    let html = "";

    if (sec === "systems") {
      html = hdr(t("g_systems")) + bySec("Systems").map((p) => {
        const lbl = (p.titles && p.titles[state.lang]) || p.title;
        return `<a href="#/${state.lang}/page/${p.id}" class="${activeRoute.rest === p.id ? "active" : ""}"><span>${esc(lbl)}</span></a>`;
      }).join("");
    } else if (sec === "items") {
      const kinds = ["All", "Building", "Weapon", "Apparel", "Consumable", "Material", "Artifact", "Scroll", "Prosthetic", "Plant", "Creature"];
      const catalogIds = [
        "RWoM/Buildings/Aether_Infrastructure",
        "RWoM/Buildings/Arcane_Power_and_Defense",
        "RWoM/Buildings/Portals_and_Utility",
        "RWoM/Buildings/Production_Buildings",
        "RWoM/Equipment_and_Items/Weapons_and_Staves",
        "RWoM/Equipment_and_Items/Apparel_and_Artifacts",
        "RWoM/Equipment_and_Items/Consumables_and_Materials",
        "RWoM/Equipment_and_Items/Gems_and_Enchantments",
        "RWoM/Equipment_and_Items/Scrolls_and_Tomes",
        "RWoM/Equipment_and_Items/Prosthetics_and_Implants",
        "RWoM/Golems/Golems_Overview",
        "RWoM/Golems/Golem_Types",
        "RWoM/Golems/Golem_Upgrades",
        "RWoM/Research/Research_Tree"
      ];
      const catLinks = catalogIds.map((id) => metaById[id]).filter(Boolean).map((p) => {
        const lbl = (p.titles && p.titles[state.lang]) || p.title;
        return `<a href="#/${state.lang}/page/${p.id}" class="${activeRoute.rest === p.id ? "active" : ""}"><span>${esc(lbl)}</span></a>`;
      }).join("");
      const kindBtns = kinds.map((k) =>
        `<a href="#/${state.lang}/items" data-sb-kind="${k}" class="${activeRoute.view === "items" && state.ifKind === k ? "active" : ""}"><span>${esc(t("k_" + k) || k)}</span></a>`
      ).join("");
      html = hdr(t("nav_items")) + kindBtns + `<div class="sb-divider"></div>` + hdr(t("g_catalogs")) + catLinks;
    } else if (sec === "addons") {
      html = hdr(`${t("g_addons")}`) + addons.map((a) => {
        const locName = (a.titles && a.titles[state.lang]) || a.about.name.replace(/^RWoM:\s*/i, "");
        const isAct = (activeRoute.view === "addon" && activeRoute.rest === a.id) || (activeRoute.view === "page" && activeRoute.rest.startsWith(`Addons/${a.id}/`));
        const shortSum = (a.summaries && (a.summaries[state.lang] || a.summaries.en)) || "";
        const subs = (isAct && a.subPages && a.subPages.length)
          ? a.subPages.map((sp) => {
              const st = (sp.titles && (sp.titles[state.lang] || sp.titles.en)) || sp.id.split("/").pop();
              return `<a href="#/${state.lang}/page/${sp.id}" class="nav-sublink ${activeRoute.rest === sp.id ? "active" : ""}">↳ ${esc(st)}</a>`;
            }).join("")
          : "";
        return `<a href="#/${state.lang}/addon/${a.id}" class="addon-nav-link ${activeRoute.view === "addon" && activeRoute.rest === a.id ? "active" : ""}">
          <span class="nav-addon-left"><span>${esc(locName.replace(/^RWoM:\s*/i, ""))}</span>${shortSum ? `<span class="nav-addon-desc">${esc(shortSum.slice(0, 56))}${shortSum.length > 56 ? "…" : ""}</span>` : ""}</span>
          <span class="nav-ver">${esc(a.about.version || "")}</span>
        </a>${subs}`;
      }).join("");
    } else if (sec === "bestiary") {
      const data = state.bestiary || { affinityLabels: {}, reproLabels: {} };
      const affs = ["All", "Pure", "Anima", "Wild", "Necrotic", "Void"];
      const repros = ["All", "Viviparous", "Oviparous", "CorpseParasite", "BuddingFission", "SporeBloom"];
      const afLbl = (af) => af === "All" ? t("filter_all") : (data.affinityLabels[af]?.[state.lang] || data.affinityLabels[af]?.en || af);
      const rpLbl = (rp) => rp === "All" ? t("filter_all") : (data.reproLabels[rp]?.[state.lang] || data.reproLabels[rp]?.en || rp);
      html = hdr(t("nav_bestiary"))
        + affs.map((af) => `<a href="#/${state.lang}/bestiary" data-sb-af="${af}" class="${state.bfAffinity === af ? "active" : ""}"><span>${esc(afLbl(af))}</span></a>`).join("")
        + `<div class="sb-divider"></div>`
        + repros.map((rp) => `<a href="#/${state.lang}/bestiary" data-sb-rp="${rp}" class="${state.bfRepro === rp ? "active" : ""}"><span>${esc(rpLbl(rp))}</span></a>`).join("");
    } else if (sec === "classes") {
      html = hdr(t("g_classes")) + bySec("Classes").map((p) => {
        const lbl = (p.titles && p.titles[state.lang]) || p.title;
        return `<a href="#/${state.lang}/page/${p.id}" class="${activeRoute.rest === p.id ? "active" : ""}">${esc(lbl)}</a>`;
      }).join("");
    } else if (sec === "world") {
      const worldPages = bySec("World & Factions").concat(bySec("Core")).concat(bySec("Integrations"));
      html = hdr(t("g_world")) + worldPages.map((p) => {
        const lbl = (p.titles && p.titles[state.lang]) || p.title;
        return `<a href="#/${state.lang}/page/${p.id}" class="${activeRoute.rest === p.id ? "active" : ""}"><span>${esc(lbl)}</span></a>`;
      }).join("");
    } else if (sec === "calculator") {
      html = hdr(t("nav_calc"))
        + `<a href="#/${state.lang}/calculator" class="active">${esc(t("calc_title"))}</a>`
        + `<a href="#/${state.lang}/page/RWoM/Systems/Aether_Flow">${esc((metaById["RWoM/Systems/Aether_Flow"]?.titles?.[state.lang]) || "Aether Flow")}</a>`
        + `<a href="#/${state.lang}/addon/RWOM-Aether-Medicine">RWoM: Aether Medicine</a>`
        + `<a href="#/${state.lang}/bestiary">${esc(t("nav_bestiary"))}</a>`;
    } else {
      // Home: clean compact section directory
      html = hdr(t("g_core"))
        + `<a href="#/${state.lang}/home" class="active">${esc(t("nav_home"))}</a>`
        + `<a href="#/${state.lang}/page/RWoM/Systems/Aether_Flow">${esc(t("nav_systems"))} (${state.pagesMeta.filter((p) => p.section === "Systems").length})</a>`
        + `<a href="#/${state.lang}/items">${esc(t("nav_items"))} (${Object.keys(state.itemsDb || {}).length})</a>`
        + `<a href="#/${state.lang}/addons">${esc(t("nav_addons"))} (${(state.ecosystem?.addons || []).length})</a>`
        + `<a href="#/${state.lang}/bestiary">${esc(t("nav_bestiary"))} (50)</a>`
        + `<a href="#/${state.lang}/page/RWoM/Classes/Classes_Index">${esc(t("nav_classes"))} (43)</a>`
        + `<a href="#/${state.lang}/page/RWoM/World_and_Factions/Factions_and_Enemies">${esc(t("nav_world"))}</a>`
        + `<a href="#/${state.lang}/calculator">${esc(t("nav_calc"))}</a>`;
    }

    sb.innerHTML = `<div class="nav-group">${html}</div>`;
    sb.querySelectorAll("[data-sb-kind]").forEach((a) => a.addEventListener("click", (e) => {
      e.preventDefault();
      state.ifKind = a.dataset.sbKind;
      if (activeRoute.view !== "items") go("items");
      else { renderSidebar(activeRoute); renderItemsExplorer(); }
    }));
    sb.querySelectorAll("[data-sb-af]").forEach((a) => a.addEventListener("click", (e) => {
      e.preventDefault();
      state.bfAffinity = a.dataset.sbAf;
      if (activeRoute.view !== "bestiary") go("bestiary");
      else { renderSidebar(activeRoute); renderBestiary(); }
    }));
    sb.querySelectorAll("[data-sb-rp]").forEach((a) => a.addEventListener("click", (e) => {
      e.preventDefault();
      state.bfRepro = a.dataset.sbRp;
      if (activeRoute.view !== "bestiary") go("bestiary");
      else { renderSidebar(activeRoute); renderBestiary(); }
    }));
    sb.querySelectorAll("a").forEach((a) => a.addEventListener("click", () => sb.classList.remove("open")));

    if (state._lastSbSec === sec) sb.scrollTop = prevScroll;
    else { sb.scrollTop = 0; state._lastSbSec = sec; }
    const activeEl = sb.querySelector("a.active");
    if (activeEl) {
      const sRect = sb.getBoundingClientRect();
      const aRect = activeEl.getBoundingClientRect();
      if (aRect.top < sRect.top || aRect.bottom > sRect.bottom) activeEl.scrollIntoView({ block: "nearest" });
    }
  }

  function renderHome() {
    const eco = state.ecosystem;
    const mm = eco.mainMod;
    const bestCount = state.bestiary?.creatures?.length || 0;
    const itemCount = Object.keys(state.itemsDb || {}).length;
    document.getElementById("toc").innerHTML = "";
    document.getElementById("content").innerHTML = `
      <section class="hero">
        <h1>${esc(t("hero_title"))}</h1>
        <p>${esc(t("hero_sub"))}</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="#/${state.lang}/items">${esc(t("nav_items"))} (${itemCount})</a>
          <a class="btn" href="#/${state.lang}/addons">${esc(t("btn_addons"))}</a>
          <a class="btn" href="#/${state.lang}/bestiary">${esc(t("btn_bestiary"))}</a>
          <a class="btn" href="#/${state.lang}/calculator">${esc(t("btn_calc"))}</a>
          <a class="btn" href="https://github.com/kelnmaari/RWoM" target="_blank" rel="noopener">GitHub ↗</a>
          ${mm.about.workshopId ? `<a class="btn" href="https://steamcommunity.com/sharedfiles/filedetails/?id=${esc(mm.about.workshopId)}" target="_blank" rel="noopener">Steam ↗</a>` : ""}
          <a class="btn" href="https://discord.gg/H2KPpBn4w6" target="_blank" rel="noopener">Discord ↗</a>
        </div>
      </section>

      <div class="stat-grid">
        <div class="stat-card"><div class="stat-num">${itemCount}</div><div class="stat-lbl">${esc(t("st_items"))}</div></div>
        <div class="stat-card"><div class="stat-num">${eco.addonCount}</div><div class="stat-lbl">${esc(t("st_addons"))}</div></div>
        <div class="stat-card"><div class="stat-num">${bestCount}</div><div class="stat-lbl">${esc(t("st_bestiary"))}</div></div>
        <div class="stat-card"><div class="stat-num">${mm.counts.AbilityDef}</div><div class="stat-lbl">${esc(t("st_abilities"))}</div></div>
        <div class="stat-card"><div class="stat-num">${mm.counts.BuildingDef}</div><div class="stat-lbl">${esc(t("st_buildings"))}</div></div>
        <div class="stat-card"><div class="stat-num">${mm.counts.RecipeDef}</div><div class="stat-lbl">${esc(t("st_recipes"))}</div></div>
        <div class="stat-card"><div class="stat-num">${eco.integrations.modules.length}</div><div class="stat-lbl">${esc(t("st_compat"))}</div></div>
      </div>

      <h2>${esc(t("addons_title"))}</h2>
      <div class="card-grid">${eco.addons.map(renderAddonCard).join("")}</div>

      <p style="margin-top:28px;color:var(--muted);font-size:0.82rem;">
        ${esc(t("synced_at"))} <code>${esc(eco.generatedAt)}</code> ·
        ${mm.about.workshopId ? `<a href="https://steamcommunity.com/sharedfiles/filedetails/?id=${esc(mm.about.workshopId)}" target="_blank" rel="noopener">Main</a>` : "Main"} <code>${esc(mm.about.version)}</code> ·
        ${eco.core.about.workshopId ? `<a href="https://steamcommunity.com/sharedfiles/filedetails/?id=${esc(eco.core.about.workshopId)}" target="_blank" rel="noopener">Core</a>` : "Core"} <code>${esc(eco.core.about.version)}</code> ·
        ${eco.integrations.about.workshopId ? `<a href="https://steamcommunity.com/sharedfiles/filedetails/?id=${esc(eco.integrations.about.workshopId)}" target="_blank" rel="noopener">Integrations</a>` : "Integrations"} <code>${esc(eco.integrations.about.version)}</code>
      </p>
      ${renderSourcesFooter([
        { label: "RWoM/About/About.xml", url: "https://github.com/kelnmaari/RWoM/blob/main/About/About.xml" },
        { label: "RWOM-Core/About/About.xml", url: "https://github.com/kelnmaari/RWOM-Core/blob/main/About/About.xml" },
        { label: "RWOM-Integrations/About/About.xml", url: "https://github.com/kelnmaari/RWOM-Integrations/blob/main/About/About.xml" },
        { label: "RWoM-Wiki/scripts/extract_items_recipes.py", url: "https://github.com/kelnmaari/RWoM-Wiki/blob/main/scripts/extract_items_recipes.py" }
      ])}
    `;
  }

  function renderAddonCard(a) {
    const img = a.preview ? `<a href="#/${state.lang}/addon/${a.id}"><img src="${esc(a.preview)}" alt="${esc(a.about.name)}" loading="lazy" /></a>` : "";
    const locTitle = (a.titles && a.titles[state.lang]) || a.about.name;
    const summary = (a.summaries && (a.summaries[state.lang] || a.summaries.en)) || "";
    const ws = a.about.workshopId ? `<a class="badge" href="https://steamcommunity.com/sharedfiles/filedetails/?id=${esc(a.about.workshopId)}" target="_blank" rel="noopener">Steam ↗</a>` : "";
    const subs = (a.subPages || []).map((sp) => {
      const st = (sp.titles && (sp.titles[state.lang] || sp.titles.en)) || sp.id.split("/").pop();
      return `<a class="subpage-pill" href="#/${state.lang}/page/${sp.id}">${esc(st)}</a>`;
    }).join("");
    const pills = [
      a.counts.BuildingDef ? `<span class="badge">${a.counts.BuildingDef} ${esc(t("k_Building"))}</span>` : "",
      a.counts.ThingDef ? `<span class="badge">${a.counts.ThingDef} ${esc(t("k_Item"))}</span>` : "",
      a.counts.RecipeDef ? `<span class="badge">${a.counts.RecipeDef} ${esc(t("k_RecipeDef"))}</span>` : "",
      a.counts.ResearchProjectDef ? `<span class="badge">${a.counts.ResearchProjectDef} ${esc(t("k_ResearchProjectDef"))}</span>` : "",
      a.counts.PawnKindDef ? `<span class="badge">${a.counts.PawnKindDef} ${esc(t("k_Creature"))}</span>` : ""
    ].filter(Boolean).join("");
    return `
      <div class="addon-card">
        ${img}
        <div class="addon-card-body">
          <h3><a href="#/${state.lang}/addon/${a.id}">${esc(locTitle)}</a></h3>
          <div class="addon-meta"><span class="badge badge-gold">v${esc(a.about.version || "?")}</span>${ws}<a class="badge" href="${esc(a.repoUrl)}" target="_blank" rel="noopener">GitHub ↗</a></div>
          ${summary ? `<p class="addon-summary">${esc(summary)}</p>` : ""}
          <div class="addon-meta">${pills}</div>
          ${subs ? `<div class="subpage-pills">${subs}</div>` : ""}
        </div>
      </div>`;
  }

  function renderAddons() {
    document.getElementById("toc").innerHTML = "";
    const eco = state.ecosystem;
    document.getElementById("content").innerHTML = `
      <article class="article">
        <h1>${esc(t("addons_title"))}</h1>
        <p>${esc(t("synced_at"))} <code>${esc(eco.generatedAt)}</code></p>
        <div class="card-grid">${eco.addons.map(renderAddonCard).join("")}</div>
      </article>
    `;
  }

  async function renderItemsExplorer() {
    await ensureItemDescs(state.lang);
    const items = Object.values(state.itemsDb || {});
    const kinds = ["All", "Building", "Weapon", "Apparel", "Consumable", "Material", "Artifact", "Scroll", "Prosthetic", "Plant", "Creature"];
    const mods = ["All", "RWoM", ...(state.ecosystem?.addons || []).map((a) => a.id)];

    const q = (state.ifQuery || "").trim().toLowerCase();
    const filtered = items.filter((it) => {
      if (state.ifKind !== "All" && it.k !== state.ifKind) return false;
      if (state.ifMod !== "All" && it.m !== state.ifMod) return false;
      if (state.ifOnlyRecipes && !(it.cb?.length || it.ui?.length)) return false;
      if (q) {
        const lbl = (defLabel(it.d) || it.l || "").toLowerCase();
        const dsc = itemDesc(it.d).toLowerCase();
        if (!lbl.includes(q) && !it.d.toLowerCase().includes(q) && !dsc.includes(q)) return false;
      }
      return true;
    }).sort((a, b) => (b.i ? 1 : 0) - (a.i ? 1 : 0) || (defLabel(a.d) || a.l).localeCompare(defLabel(b.d) || b.l));

    const cards = filtered.slice(0, 180).map((it) => {
      const lbl = defLabel(it.d) || it.l;
      const dsc = itemDesc(it.d);
      const ico = it.i ? `<img src="${esc(it.i)}" alt="${esc(lbl)}" loading="lazy" />` : "◇";
      const recBadges = [
        it.cb?.length ? `<span class="badge">← ${it.cb.length}</span>` : "",
        it.ui?.length ? `<span class="badge badge-gold">→ ${it.ui.length}</span>` : ""
      ].filter(Boolean).join("");
      return `
        <a class="item-card" href="#/${state.lang}/item/${encodeURIComponent(it.d)}">
          <div class="item-card-ico">${ico}</div>
          <div class="item-card-body">
            <div class="item-card-title">${esc(lbl)}</div>
            <div class="item-card-meta">
              <span class="badge">${esc(t("k_" + it.k) || it.k)}</span>
              <span>${esc(it.m.replace("RWOM-", ""))}</span>
              ${recBadges}
            </div>
            ${dsc ? `<div class="item-card-desc">${esc(dsc)}</div>` : ""}
          </div>
        </a>`;
    }).join("");

    document.getElementById("toc").innerHTML = "";
    document.getElementById("content").innerHTML = `
      <article class="article">
        <h1>${esc(t("items_title"))}</h1>
        <p>${esc(t("items_sub"))}</p>
        <div class="filter-bar">
          <input id="if-q" type="text" value="${esc(state.ifQuery)}" placeholder="${esc(t("search_items"))}" />
          <select id="if-mod">${mods.map((m) => `<option value="${esc(m)}" ${state.ifMod === m ? "selected" : ""}>${esc(m === "All" ? t("all_mods") : m.replace("RWOM-", ""))}</option>`).join("")}</select>
          <label style="display:flex;align-items:center;gap:5px;font-size:0.84rem;color:var(--muted);cursor:pointer;">
            <input id="if-rec" type="checkbox" ${state.ifOnlyRecipes ? "checked" : ""} /> ${esc(t("only_recipes"))}
          </label>
          <span class="badge badge-gold">${filtered.length} / ${items.length}</span>
        </div>
        <div class="filter-bar" style="margin-top:0;">
          ${kinds.map((k) => `<button class="chip ${state.ifKind === k ? "active" : ""}" data-ik="${k}">${esc(t("k_" + k) || k)}</button>`).join("")}
        </div>
        <div class="item-grid">${cards || `<div class="notice">${esc(t("search_empty"))}</div>`}</div>
      </article>
    `;

    document.getElementById("if-q").addEventListener("input", (e) => {
      state.ifQuery = e.target.value;
      const pos = e.target.selectionStart;
      renderItemsExplorer().then(() => {
        const inp = document.getElementById("if-q");
        if (inp) { inp.focus(); inp.setSelectionRange(pos, pos); }
      });
    });
    document.getElementById("if-mod").addEventListener("change", (e) => { state.ifMod = e.target.value; renderItemsExplorer(); });
    document.getElementById("if-rec").addEventListener("change", (e) => { state.ifOnlyRecipes = e.target.checked; renderItemsExplorer(); });
    document.querySelectorAll("[data-ik]").forEach((b) => b.addEventListener("click", () => { state.ifKind = b.dataset.ik; renderItemsExplorer(); }));
  }

  async function renderItemDetail(defName) {
    await ensureItemDescs(state.lang);
    const it = state.itemsDb && state.itemsDb[defName];
    document.getElementById("toc").innerHTML = "";
    if (!it) {
      document.getElementById("content").innerHTML = `<div class="notice">${esc(t("search_empty"))} <code>${esc(defName)}</code></div>`;
      return;
    }
    const lbl = defLabel(defName) || it.l || defName;
    const dsc = itemDesc(defName);
    const ico = it.i ? `<img src="${esc(it.i)}" alt="${esc(lbl)}" />` : `<span style="font-size:2rem;color:var(--muted);">◇</span>`;
    const modLink = it.m === "RWoM"
      ? `<a class="badge badge-gold" href="#/${state.lang}/page/RWoM/Overview">RWoM Core</a>`
      : `<a class="badge badge-gold" href="#/${state.lang}/addon/${encodeURIComponent(it.m)}">${esc(it.m)}</a>`;

    const STAT_NAMES = {
      en: { MarketValue: "💰 Market Value", Mass: "⚖ Mass", MaxHitPoints: "❤ HP", Size: "⊞ Size", Power: "⚡ Power", WorkToMake: "⚒ Work", WorkToBuild: "⚒ Build Work", ArmorRating_Sharp: "🛡 Sharp Armor", ArmorRating_Blunt: "🛡 Blunt Armor", MeleePower: "⚔ Melee Power", Range: "◎ Range", Beauty: "✦ Beauty", MedicalPotency: "✚ Med. Potency", Nutrition: "🍎 Nutrition" },
      ru: { MarketValue: "💰 Цена", Mass: "⚖ Масса", MaxHitPoints: "❤ Прочность", Size: "⊞ Размер", Power: "⚡ Мощность", WorkToMake: "⚒ Работа", WorkToBuild: "⚒ Постройка", ArmorRating_Sharp: "🛡 Острый", ArmorRating_Blunt: "🛡 Тупой", MeleePower: "⚔ Ближний бой", Range: "◎ Дальность", Beauty: "✦ Красота", MedicalPotency: "✚ Мед. сила", Nutrition: "🍎 Питательность" },
      zh: { MarketValue: "💰 价值", Mass: "⚖ 重量", MaxHitPoints: "❤ 耐久", Size: "⊞ 尺寸", Power: "⚡ 电力", WorkToMake: "⚒ 工时", WorkToBuild: "⚒ 建造工时", ArmorRating_Sharp: "🛡 利器护甲", ArmorRating_Blunt: "🛡 钝器护甲", MeleePower: "⚔ 近战伤害", Range: "◎ 射程", Beauty: "✦ 美观度", MedicalPotency: "✚ 药效", Nutrition: "🍎 营养" },
      ja: { MarketValue: "💰 価値", Mass: "⚖ 質量", MaxHitPoints: "❤ 耐久力", Size: "⊞ サイズ", Power: "⚡ 電力", WorkToMake: "⚒ 工数", WorkToBuild: "⚒ 建設工数", ArmorRating_Sharp: "🛡 鋭利装甲", ArmorRating_Blunt: "🛡 打撃装甲", MeleePower: "⚔ 近接威力", Range: "◎ 射程", Beauty: "✦ 美しさ", MedicalPotency: "✚ 医療効果", Nutrition: "🍎 栄養" },
      pt: { MarketValue: "💰 Valor", Mass: "⚖ Massa", MaxHitPoints: "❤ Vida", Size: "⊞ Tamanho", Power: "⚡ Energia", WorkToMake: "⚒ Trabalho", WorkToBuild: "⚒ Obra", ArmorRating_Sharp: "🛡 Arm. Corte", ArmorRating_Blunt: "🛡 Arm. Impacto", MeleePower: "⚔ Corpo a Corpo", Range: "◎ Alcance", Beauty: "✦ Beleza", MedicalPotency: "✚ Pot. Médica", Nutrition: "🍎 Nutrição" },
      "pt-BR": { MarketValue: "💰 Valor", Mass: "⚖ Massa", MaxHitPoints: "❤ Vida", Size: "⊞ Tamanho", Power: "⚡ Energia", WorkToMake: "⚒ Trabalho", WorkToBuild: "⚒ Obra", ArmorRating_Sharp: "🛡 Arm. Corte", ArmorRating_Blunt: "🛡 Arm. Impacto", MeleePower: "⚔ Corpo a Corpo", Range: "◎ Alcance", Beauty: "✦ Beleza", MedicalPotency: "✚ Pot. Médica", Nutrition: "🍎 Nutrição" },
      es: { MarketValue: "💰 Valor", Mass: "⚖ Masa", MaxHitPoints: "❤ Vida", Size: "⊞ Tamaño", Power: "⚡ Energía", WorkToMake: "⚒ Trabajo", WorkToBuild: "⚒ Obra", ArmorRating_Sharp: "🛡 Arm. Filo", ArmorRating_Blunt: "🛡 Arm. Cont.", MeleePower: "⚔ Cuerpo a Cuerpo", Range: "◎ Alcance", Beauty: "✦ Belleza", MedicalPotency: "✚ Pot. Médica", Nutrition: "🍎 Nutrición" },
      tr: { MarketValue: "💰 Değer", Mass: "⚖ Kütle", MaxHitPoints: "❤ Can", Size: "⊞ Boyut", Power: "⚡ Güç", WorkToMake: "⚒ İş", WorkToBuild: "⚒ İnşa", ArmorRating_Sharp: "🛡 Keskin Zırh", ArmorRating_Blunt: "🛡 Ezici Zırh", MeleePower: "⚔ Yakın Güç", Range: "◎ Menzil", Beauty: "✦ Güzellik", MedicalPotency: "✚ Tıbbi Güç", Nutrition: "🍎 Besin" },
      uk: { MarketValue: "💰 Ціна", Mass: "⚖ Маса", MaxHitPoints: "❤ Міцність", Size: "⊞ Розмір", Power: "⚡ Потужність", WorkToMake: "⚒ Робота", WorkToBuild: "⚒ Будівництво", ArmorRating_Sharp: "🛡 Гострий", ArmorRating_Blunt: "🛡 Тупий", MeleePower: "⚔ Ближній бій", Range: "◎ Дальність", Beauty: "✦ Краса", MedicalPotency: "✚ Мед. сила", Nutrition: "🍎 Поживність" }
    };
    const statLabels = STAT_NAMES[state.lang] || STAT_NAMES.en;
    const statPills = Object.entries(it.st || {}).filter(([k]) => statLabels[k]).map(([k, v]) =>
      `<div class="stat-pill"><small>${esc(statLabels[k])}</small><strong>${esc(v)}</strong></div>`
    ).join("");
    const resPills = (it.res || []).map((r) =>
      `<div class="stat-pill"><small>${esc(t("research_req"))}</small><strong>${esc(defLabel(r) || r)}</strong></div>`
    ).join("");

    const cbHtml = (it.cb && it.cb.length)
      ? `<div class="recipe-list">${it.cb.map(renderRecipeCard).join("")}</div>`
      : `<p style="color:var(--muted);">${esc(t("no_recipes"))}</p>`;

    const uiHtml = (it.ui && it.ui.length)
      ? `<h2>${esc(t("used_in"))} (${it.ui.length})</h2><div class="recipe-list">${it.ui.map(renderRecipeCard).join("")}</div>`
      : "";

    const dropsHtml = (it.dr && Object.keys(it.dr).length)
      ? `<h2>${esc(t("lbl_drops"))}</h2><div class="recipe-flow">${Object.entries(it.dr).map(([dd, dq]) => ingChipHtml(dd, typeof dq === "number" ? dq : "")).join("")}</div>`
      : "";

    document.getElementById("content").innerHTML = `
      <article class="article">
        <div class="item-hero">
          <div class="item-hero-ico">${ico}</div>
          <div class="item-hero-body">
            <h1>${esc(lbl)}</h1>
            <div class="addon-meta">
              <span class="badge">${esc(t("k_" + it.k) || it.k)}</span>
              ${modLink}
              <code data-no-hydrate>${esc(defName)}</code>
            </div>
            ${dsc ? `<p style="margin:10px 0 0;line-height:1.55;">${esc(dsc)}</p>` : ""}
          </div>
        </div>
        ${(statPills || resPills) ? `<h2>${esc(t("stats_lbl"))}</h2><div class="stat-pills">${statPills}${resPills}</div>` : ""}
        <h2>${esc(t("crafted_from"))}</h2>
        ${cbHtml}
        ${uiHtml}
        ${dropsHtml}
        ${renderSourcesFooter([{ label: `${it.m}/${it.f}`, url: `${it.r}/blob/main/${it.f}` }])}
      </article>`;
  }

  async function renderAddonDetail(addonId) {
    await ensureItemDescs(state.lang);
    const a = state.ecosystem.addons.find((x) => x.id === addonId);
    if (!a) { renderHome(); return; }
    const overviewId = `Addons/${addonId}/Overview`;
    let overviewPage = null;
    try { overviewPage = await loadPage(overviewId, state.lang); } catch { overviewPage = null; }

    const isLoc = Boolean(overviewPage && overviewPage.localized && overviewPage.lang === state.lang);
    const overviewHtml = overviewPage ? overviewPage.html : "";
    const overviewNotice = overviewHtml && state.lang !== "en" && !isLoc
      ? `<div class="notice">${esc(t("fallback_note"))}</div>`
      : "";

    const catalog = a.catalog || [];
    const catKinds = ["All", ...Array.from(new Set(catalog.map((e) => e.kind)))];
    if (!catKinds.includes(state.addonCatTab)) state.addonCatTab = "All";
    const shownCat = state.addonCatTab === "All" ? catalog : catalog.filter((e) => e.kind === state.addonCatTab);

    const catalogRows = shownCat.map((e) => {
      const locName = (e.labels && (e.labels[state.lang] || e.labels.en)) || defLabel(e.defName) || e.label;
      const locDesc = (e.descriptions && (e.descriptions[state.lang] || e.descriptions.en)) || itemDesc(e.defName) || e.description;
      const it = state.itemsDb && state.itemsDb[e.defName];
      const icPath = e.icon || (it && it.i) || "";
      const icCell = icPath ? `<img class="tbl-ico" src="${esc(icPath)}" alt="" loading="lazy" />` : "";
      const nameHtml = it
        ? `<a href="#/${state.lang}/item/${encodeURIComponent(e.defName)}"><strong>${esc(capFirst(locName))}</strong></a>`
        : `<strong>${esc(capFirst(locName))}</strong>`;
      let extraHtml = "";
      if (it && it.cb && it.cb.length) {
        const ings = (it.cb[0].ingredients || []).slice(0, 4).map((ig) => {
          const idn = ig.defs ? ig.defs[0] : ig.cats ? ig.cats[0] : "";
          return idn ? ingChipHtml(idn, ig.count, !ig.defs) : "";
        }).join(" ");
        if (ings) extraHtml = `<div class="recipe-flow" style="margin-top:5px;">${ings}</div>`;
      } else if (e.extra && e.extra.products) {
        extraHtml = `<div class="recipe-flow" style="margin-top:5px;">${Object.entries(e.extra.products).map(([pd, pq]) => ingChipHtml(pd, pq)).join(" ")}</div>`;
      }
      return `
      <tr>
        <td style="width:44px;">${icCell}</td>
        <td><span class="badge">${esc(t("k_" + (e.itemKind || e.kind)) || e.kind)}</span></td>
        <td>${nameHtml}<br/><code data-no-hydrate>${esc(e.defName)}</code>${extraHtml}</td>
        <td>${esc(locDesc)}</td>
      </tr>`;
    }).join("");

    const srcItems = [];
    const seenUrls = new Set();
    const pushSrc = (it) => {
      const url = typeof it === "string" ? it : it.url;
      if (!url || seenUrls.has(url)) return;
      seenUrls.add(url);
      srcItems.push(it);
    };
    if (overviewPage && overviewPage.sources) overviewPage.sources.forEach(pushSrc);
    (a.sourceFiles || []).forEach((f) => pushSrc({ label: `${a.id}/${f}`, url: `${a.repoUrl || ("https://github.com/kelnmaari/" + a.id)}/blob/main/${f}` }));

    const titleText = (isLoc && overviewPage.title) ? overviewPage.title : ((a.titles && a.titles[state.lang]) || a.about.name);
    const summary = (a.summaries && (a.summaries[state.lang] || a.summaries.en)) || "";
    const wsBtn = a.about.workshopId ? `<a class="btn btn-primary" href="https://steamcommunity.com/sharedfiles/filedetails/?id=${esc(a.about.workshopId)}" target="_blank" rel="noopener">Steam Workshop ↗</a>` : "";
    const subPills = (a.subPages || []).map((sp) => {
      const st = (sp.titles && (sp.titles[state.lang] || sp.titles.en)) || sp.id.split("/").pop();
      return `<a class="subpage-pill" href="#/${state.lang}/page/${sp.id}">📄 ${esc(st)}</a>`;
    }).join("");

    document.getElementById("toc").innerHTML = "";
    document.getElementById("content").innerHTML = `
      <article class="article">
        <div class="addon-hero">
          ${a.preview ? `<img src="${esc(a.preview)}" alt="${esc(titleText)}" />` : ""}
          <div class="addon-hero-body">
            <h1>${esc(titleText)} <span class="badge badge-gold">v${esc(a.about.version || "?")}</span></h1>
            ${summary ? `<p style="margin:6px 0 10px;color:var(--text);">${esc(summary)}</p>` : ""}
            <div class="addon-meta">
              <span>${esc(t("meta_pkg"))}: <code data-no-hydrate>${esc(a.about.packageId)}</code></span>
              <span>${esc(t("meta_cs"))}: <code data-no-hydrate>${a.csFiles}</code></span>
            </div>
            <div class="hero-actions" style="margin-top:10px;">
              ${wsBtn}
              <a class="btn" href="${esc(a.repoUrl)}" target="_blank" rel="noopener">GitHub ↗</a>
              <a class="btn" href="#/${state.lang}/items">${esc(t("nav_items"))}</a>
            </div>
            ${subPills ? `<div class="subpage-pills">${subPills}</div>` : ""}
          </div>
        </div>
        ${overviewNotice}${overviewHtml}
        <h2>${esc(t("live_defs"))} (${catalog.length})</h2>
        <div class="filter-bar">
          ${catKinds.map((ck) => `<button class="chip ${state.addonCatTab === ck ? "active" : ""}" data-ack="${ck}">${esc(t("k_" + ck) || ck)}</button>`).join("")}
        </div>
        <div class="table-wrap"><table class="wikitable">
          <tr><th></th><th>${esc(t("col_type"))}</th><th>${esc(t("col_name"))}</th><th>${esc(t("col_desc"))}</th></tr>
          ${catalogRows || `<tr><td colspan="4">${esc(t("no_defs"))}</td></tr>`}
        </table></div>
        ${renderSourcesFooter(srcItems)}
      </article>
    `;
    const contentEl = document.getElementById("content");
    contentEl.querySelectorAll("a.wikilink").forEach((lnk) => {
      const href = lnk.getAttribute("href") || "";
      lnk.setAttribute("href", href.replace(/^#\/en\//, `#/${state.lang}/`));
    });
    contentEl.querySelectorAll("[data-ack]").forEach((b) => b.addEventListener("click", () => {
      state.addonCatTab = b.dataset.ack;
      renderAddonDetail(addonId);
    }));
    hydrateDefLabels(contentEl);
  }

  function renderBestiary() {
    const data = state.bestiary;
    const affs = ["All", "Pure", "Anima", "Wild", "Necrotic", "Void"];
    const repros = ["All", "Viviparous", "Oviparous", "CorpseParasite", "BuddingFission", "SporeBloom"];
    const afLbl = (af) => af === "All" ? t("filter_all") : (data.affinityLabels[af]?.[state.lang] || data.affinityLabels[af]?.en || af);
    const rpLbl = (rp) => rp === "All" ? t("filter_all") : (data.reproLabels[rp]?.[state.lang] || data.reproLabels[rp]?.en || rp);

    document.getElementById("toc").innerHTML = "";
    const filtered = data.creatures.filter((c) => {
      if (state.bfAffinity !== "All" && c.affinity !== state.bfAffinity) return false;
      if (state.bfRepro !== "All" && c.reproduction !== state.bfRepro) return false;
      if (state.bfQuery) {
        const q = state.bfQuery.toLowerCase();
        const name = (c.labels[state.lang] || c.labels.en || c.defName).toLowerCase();
        const desc = (c.descriptions[state.lang] || c.descriptions.en || "").toLowerCase();
        const biomes = Object.keys(c.biomes || {}).join(" ").toLowerCase();
        if (!name.includes(q) && !desc.includes(q) && !c.defName.toLowerCase().includes(q) && !biomes.includes(q)) return false;
      }
      return true;
    });

    const cards = filtered.map((c) => {
      const name = c.labels[state.lang] || c.labels.en || c.defName;
      const desc = c.descriptions[state.lang] || c.descriptions.en || "";
      const biomes = Object.entries(c.biomes || {}).map(([b, w]) => `${b} (${w})`).join(", ");
      const draw = (c.drawSizes || []).slice(-1)[0] || "?";
      const dropsHtml = [c.meatDef, c.leatherDef, ...Object.keys(c.butcherProducts || {})].filter(Boolean)
        .map((k) => ingChipHtml(k, "")).join(" ");
      return `
        <div class="creature-card">
          <div class="creature-views">
            <img src="${esc(c.sprites.east || "")}" alt="${esc(name)} E" title="East" loading="lazy" />
            <img src="${esc(c.sprites.north || "")}" alt="${esc(name)} N" title="North" loading="lazy" />
            <img src="${esc(c.sprites.south || "")}" alt="${esc(name)} S" title="South" loading="lazy" />
          </div>
          <h3><a href="#/${state.lang}/item/${encodeURIComponent(c.defName)}">${esc(name)}</a><span class="badge badge-${esc(c.affinity)}">${esc(afLbl(c.affinity))}</span></h3>
          <div class="creature-stats">
            <code data-no-hydrate>${esc(c.defName)}</code>
            <span class="badge">${esc(rpLbl(c.reproduction))}</span>
            <span>${esc(t("lbl_size"))} ${c.bodySize} · ${esc(t("lbl_draw"))} ${draw}</span>
            <span>HP×${c.healthScale} · ${esc(t("lbl_spd"))} ${c.moveSpeed}</span>
          </div>
          <p class="creature-desc">${esc(desc)}</p>
          <div class="addon-meta"><strong>${esc(t("lbl_biomes"))}:</strong> ${esc(biomes || "fallback only")}</div>
          <div class="addon-meta"><strong>${esc(t("lbl_group"))}:</strong> ${esc(c.wildGroupSize)}</div>
          <div class="recipe-flow">${dropsHtml}</div>
        </div>`;
    }).join("");

    document.getElementById("content").innerHTML = `
      <article class="article">
        <h1>${esc(t("bestiary_title"))}</h1>
        <div class="filter-bar">
          <input id="bf-q" type="text" value="${esc(state.bfQuery)}" placeholder="${esc(t("search_creatures"))}" />
          ${affs.map((af) => `<button class="chip ${state.bfAffinity === af ? "active" : ""}" data-af="${af}">${esc(afLbl(af))}</button>`).join("")}
          <select id="bf-repro">${repros.map((rp) => `<option value="${rp}" ${state.bfRepro === rp ? "selected" : ""}>${esc(rpLbl(rp))}</option>`).join("")}</select>
          <span class="badge badge-gold">${filtered.length} / ${data.creatures.length}</span>
        </div>
        <div class="creature-grid">${cards}</div>
        ${renderSourcesFooter((data.sourceFiles || []).map((f) => ({
          label: `RWOM-Aetheric-Bestiary/${f}`,
          url: `${data.repoUrl || "https://github.com/kelnmaari/RWOM-Aetheric-Bestiary"}/blob/main/${f}`
        })))}
      </article>
    `;

    document.getElementById("bf-q").addEventListener("input", (e) => {
      state.bfQuery = e.target.value;
      const pos = e.target.selectionStart;
      renderBestiary();
      const inp = document.getElementById("bf-q");
      inp.focus(); inp.setSelectionRange(pos, pos);
    });
    document.querySelectorAll("[data-af]").forEach((b) => b.addEventListener("click", () => { state.bfAffinity = b.dataset.af; renderBestiary(); }));
    document.getElementById("bf-repro").addEventListener("change", (e) => { state.bfRepro = e.target.value; renderBestiary(); });
  }

  function renderCalculator() {
    document.getElementById("toc").innerHTML = "";
    const impName = (def, fallback) => defLabel(def) || fallback;
    document.getElementById("content").innerHTML = `
      <article class="article">
        <h1>${esc(t("calc_title"))}</h1>
        <p>${esc(t("calc_desc"))}</p>
        <div class="calc-grid">
          <div class="calc-box">
            <h3>${esc(t("calc_p_title"))}</h3>
            <label>${esc(t("calc_dens"))}: <strong id="c-dens-v">120%</strong></label>
            <input id="c-dens" type="range" min="0" max="250" step="5" value="120" />
            <label>${esc(t("calc_imp"))}</label>
            <select id="c-imp" style="width:100%;padding:7px;border-radius:7px;background:var(--bg);color:var(--text);border:1px solid var(--border);">
              <option value="Pure">${esc(impName("TM_ManaCrystal_Pure", "Pure Mana"))} (-1)</option>
              <option value="Necrotic">${esc(impName("TM_Impurity_NecroticMiasma", "Necrotic Miasma"))} (0)</option>
              <option value="Wild">${esc(impName("TM_Impurity_WildSurge", "Wild Surge"))} (1)</option>
              <option value="Anima">${esc(impName("TM_Impurity_AnimaGrace", "Anima Grace"))} (2)</option>
              <option value="Void">${esc(impName("TM_Impurity_VoidHaze", "Void Haze"))} (3)</option>
            </select>
            <div class="calc-out" id="c-out"></div>
          </div>
          <div class="calc-box">
            <h3>${esc(t("calc_b_title"))}</h3>
            <label>baseBodySize: <strong id="b-sz-v">1.25</strong></label>
            <input id="b-sz" type="range" min="0.2" max="3.0" step="0.05" value="1.25" />
            <label>Sprite Aspect (W/H): <strong id="b-asp-v">1.60</strong></label>
            <input id="b-asp" type="range" min="0.8" max="2.8" step="0.05" value="1.60" />
            <div class="calc-out" id="b-out"></div>
          </div>
        </div>
        ${renderSourcesFooter([
          { label: "RWOM-Aether-Medicine/Source", url: "https://github.com/kelnmaari/RWOM-Aether-Medicine/tree/main/Source" },
          { label: "RWOM-Aether-Appliance/Source", url: "https://github.com/kelnmaari/RWOM-Aether-Appliance/tree/main/Source" },
          { label: "RWOM-Aetheric-Bestiary/v1.7/Defs", url: "https://github.com/kelnmaari/RWOM-Aetheric-Bestiary/tree/main/v1.7/Defs" },
          { label: "RWoM/RimWorldOfMagic/AetherFlow", url: "https://github.com/kelnmaari/RWoM/tree/main/RimWorldOfMagic/RimWorldOfMagic" }
        ])}
      </article>`;

    const updateCalc = () => {
      const d = Number(document.getElementById("c-dens").value);
      const imp = document.getElementById("c-imp").value;
      document.getElementById("c-dens-v").textContent = d + "%";
      const steps = d > 50 ? Math.floor((d - 50) / 25) + 1 : 0;
      const risk = d > 180 ? t("calc_risk_high") : (d <= 40 ? t("calc_risk_safe") : t("calc_risk_mod"));
      const wildRisk = imp === "Wild" && d >= 50 ? t("calc_wild_yes") : t("calc_wild_no");
      const appMult = imp === "Anima" ? t("calc_app_anima") : imp === "Wild" ? t("calc_app_wild") : imp === "Necrotic" ? t("calc_app_necro") : imp === "Void" ? t("calc_app_void") : t("calc_app_pure");
      document.getElementById("c-out").innerHTML =
        `${esc(t("calc_steps"))}: <b>+${steps}</b><br/>${esc(t("calc_status"))}: <b>${esc(risk)}</b><br/>${esc(t("calc_wild"))}: <b>${esc(wildRisk)}</b><br/>${esc(t("calc_app"))}: <b>${esc(appMult)}</b>`;

      const bs = Number(document.getElementById("b-sz").value);
      const asp = Number(document.getElementById("b-asp").value);
      document.getElementById("b-sz-v").textContent = bs.toFixed(2);
      document.getElementById("b-asp-v").textContent = asp.toFixed(2);
      const am = Math.min(1.25, Math.max(0.96, Math.pow(asp, 0.25)));
      const adult = Math.min(4.6, (1.05 + 1.05 * bs) * am);
      document.getElementById("b-out").innerHTML =
        `aspect_mult = ${am.toFixed(2)}<br/>baby = <b>${Math.max(0.85, adult * 0.52).toFixed(2)}</b> · juv = <b>${Math.max(1.05, adult * 0.76).toFixed(2)}</b> · adult = <b>${adult.toFixed(2)}</b>`;
    };
    ["c-dens", "c-imp", "b-sz", "b-asp"].forEach((id) => document.getElementById(id).addEventListener("input", updateCalc));
    updateCalc();
  }

  async function loadPage(pid, lang = state.lang) {
    const key = `${lang}:${pid}`;
    if (state.pageCache.has(key)) return state.pageCache.get(key);
    let res = await fetch(`data/pages/${lang}/${pid}.json`);
    if (!res.ok) {
      res = await fetch(`data/pages/${pid}.json`);
      if (!res.ok) throw new Error("Page not found: " + pid);
    }
    const data = await res.json();
    state.pageCache.set(key, data);
    return data;
  }

  async function renderPage(pid) {
    const content = document.getElementById("content");
    const tocEl = document.getElementById("toc");
    content.innerHTML = `<div class="loading">Loading…</div>`;
    try {
      const p = await loadPage(pid, state.lang);
      const isLoc = Boolean(p.localized && p.lang === state.lang);
      const fallback = (state.lang !== "en" && !isLoc) ? `<div class="notice">${esc(t("fallback_note"))}</div>` : "";
      const srcLinks = p.localized ? [...(p.sources || [])] : [
        { label: `wiki/${pid}.md`, url: `https://github.com/kelnmaari/RWoM-Wiki/blob/main/wiki/${pid}.md` },
        ...(p.sources || [])
      ];
      const heading = p.localized && !/^\s*(?:<h1[\s>]|<div class="infobox-card")/i.test(p.html) ? `<h1>${esc(p.title)}</h1>` : "";
      content.innerHTML = `<article class="article">${fallback}${heading}${p.html}${renderSourcesFooter(srcLinks)}</article>`;
      content.querySelectorAll("a.wikilink").forEach((a) => {
        const href = a.getAttribute("href") || "";
        a.setAttribute("href", href.replace(/^#\/en\//, `#/${state.lang}/`));
      });
      hydrateDefLabels(content);
      if (p.toc && p.toc.length > 0) {
        tocEl.innerHTML = `<h4>${esc(t("toc_title"))}</h4>` +
          p.toc.map((h) => `<a class="lvl-${h.level}" href="#${h.id}">${esc(h.title)}</a>`).join("");
        tocEl.querySelectorAll("a").forEach((a) => a.addEventListener("click", (e) => {
          e.preventDefault();
          const target = document.getElementById(a.getAttribute("href").slice(1));
          if (target) target.scrollIntoView({ behavior: "smooth" });
        }));
      } else {
        tocEl.innerHTML = "";
      }
    } catch {
      tocEl.innerHTML = "";
      content.innerHTML = `<div class="notice">Page not found: <code>${esc(pid)}</code></div>`;
    }
  }

  async function route() {
    const r = parseRoute();
    updateChrome(r);
    renderSidebar(r);
    const lay = document.querySelector(".layout");
    if (r.view === "page") {
      lay.classList.remove("no-toc");
      await renderPage(r.rest);
      if (!document.getElementById("toc").innerHTML.trim()) lay.classList.add("no-toc");
    } else {
      lay.classList.add("no-toc");
      if (r.view === "home") renderHome();
      else if (r.view === "items") await renderItemsExplorer();
      else if (r.view === "item") await renderItemDetail(r.rest);
      else if (r.view === "addons") renderAddons();
      else if (r.view === "addon") await renderAddonDetail(r.rest);
      else if (r.view === "bestiary") renderBestiary();
      else if (r.view === "calculator") renderCalculator();
      else renderHome();
    }
    window.scrollTo(0, 0);
  }

  function setupSearch() {
    const modal = document.getElementById("search-modal");
    const input = document.getElementById("search-input");
    const results = document.getElementById("search-results");
    const open = () => { modal.classList.remove("hidden"); input.focus(); input.select(); renderResults(input.value); };
    const close = () => modal.classList.add("hidden");

    const renderResults = (q) => {
      const ql = (q || "").trim().toLowerCase();
      const hits = [];
      for (const a of (state.ecosystem?.addons || [])) {
        const locTitle = (a.titles && a.titles[state.lang]) || a.about.name;
        const sum = (a.summaries && (a.summaries[state.lang] || a.summaries.en)) || a.about.packageId;
        if (!ql || `${a.id} ${locTitle} ${a.about.name} ${sum}`.toLowerCase().includes(ql)) {
          hits.push({ href: `#/${state.lang}/addon/${a.id}`, title: locTitle, sec: `Addon v${a.about.version}`, desc: sum, ico: a.preview });
        }
      }
      if (ql) {
        for (const it of Object.values(state.itemsDb || {})) {
          const nm = defLabel(it.d) || it.l;
          if (`${nm} ${it.d} ${it.m}`.toLowerCase().includes(ql)) {
            hits.push({ href: `#/${state.lang}/item/${encodeURIComponent(it.d)}`, title: nm, sec: `${t("k_" + it.k) || it.k} · ${it.m.replace("RWOM-", "")}`, desc: it.d, ico: it.i });
          }
          if (hits.length >= 26) break;
        }
      }
      for (const p of state.searchIndex) {
        if (!ql && p.s !== "Systems") continue;
        const locTitle = (p.tt && p.tt[state.lang]) || p.t;
        const allTitles = p.tt ? Object.values(p.tt).join(" ") : p.t;
        if (!ql || `${locTitle} ${allTitles} ${p.s} ${p.d} ${p.id}`.toLowerCase().includes(ql)) {
          hits.push({ href: `#/${state.lang}/page/${p.id}`, title: locTitle, sec: p.deep ? `${p.s} ★` : p.s, desc: p.d, ico: "" });
        }
        if (hits.length >= 45) break;
      }
      results.innerHTML = hits.slice(0, 45).map((h) =>
        `<a class="search-hit" href="${h.href}"><span class="badge">${esc(h.sec)}</span><div class="search-hit-row">${h.ico ? `<img class="search-hit-ico" src="${esc(h.ico)}" alt="" />` : ""}<div><strong>${esc(h.title)}</strong><small>${esc(h.desc)}</small></div></div></a>`
      ).join("") || `<div class="search-hit">${esc(t("search_empty"))}</div>`;
      results.querySelectorAll("a").forEach((a) => a.addEventListener("click", close));
    };

    document.getElementById("search-btn").addEventListener("click", open);
    document.getElementById("search-close").addEventListener("click", close);
    modal.addEventListener("click", (e) => { if (e.target === modal) close(); });
    input.addEventListener("input", () => renderResults(input.value));
    window.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") { e.preventDefault(); open(); }
      else if (e.key === "/" && document.activeElement.tagName !== "INPUT" && document.activeElement.tagName !== "TEXTAREA") { e.preventDefault(); open(); }
      else if (e.key === "Escape") close();
    });
  }

  async function init() {
    const sel = document.getElementById("lang-select");
    sel.innerHTML = window.RWOM_LANGS.map((l) => `<option value="${l.code}">${l.name}</option>`).join("");
    sel.addEventListener("change", () => {
      const r = parseRoute();
      state.lang = sel.value;
      go(r.view, r.rest);
    });

    document.getElementById("theme-btn").addEventListener("click", () => {
      const h = document.documentElement;
      const next = h.getAttribute("data-theme") === "dark" ? "light" : "dark";
      h.setAttribute("data-theme", next);
      localStorage.setItem("rwom_wiki_theme", next);
    });
    const savedTheme = localStorage.getItem("rwom_wiki_theme");
    if (savedTheme) document.documentElement.setAttribute("data-theme", savedTheme);

    document.getElementById("menu-btn").addEventListener("click", () => {
      document.getElementById("sidebar").classList.toggle("open");
    });

    const [eco, best, meta, idx, labels, itemsDb] = await Promise.all([
      fetch("data/ecosystem.json").then((r) => r.json()),
      fetch("data/bestiary.json").then((r) => r.json()),
      fetch("data/pages_meta.json").then((r) => r.json()),
      fetch("data/search_index.json").then((r) => r.json()),
      fetch("data/labels.json").then((r) => (r.ok ? r.json() : {})).catch(() => ({})),
      fetch("data/items_db.json").then((r) => (r.ok ? r.json() : {})).catch(() => ({}))
    ]);
    state.ecosystem = eco;
    state.bestiary = best;
    state.pagesMeta = meta;
    state.searchIndex = idx;
    state.labels = labels;
    state.itemsDb = itemsDb;

    setupSearch();
    window.addEventListener("hashchange", route);
    route();
  }

  init().catch((err) => {
    document.getElementById("content").innerHTML = `<div class="notice">Failed to load Wiki data: ${esc(err.message)}</div>`;
  });
})();
