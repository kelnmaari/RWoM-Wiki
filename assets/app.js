(function () {
  const state = {
    lang: "en",
    ecosystem: null,
    bestiary: null,
    labels: {},
    pagesMeta: [],
    searchIndex: [],
    pageCache: new Map(),
    bfAffinity: "All",
    bfRepro: "All",
    bfQuery: "",
    sidebarOpen: {
      core: true,
      systems: true,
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
    if (!entry) return "";
    const raw = entry[lang] || entry.en || "";
    return capFirst(raw);
  }

  function hydrateDefLabels(rootEl) {
    if (!rootEl || !state.labels) return;
    rootEl.querySelectorAll("code").forEach((el) => {
      if (el.closest("pre") || el.classList.contains("def-sub") || el.hasAttribute("data-no-hydrate")) return;
      const raw = (el.textContent || "").trim();
      if (!raw || raw.length > 80 || /\s/.test(raw)) return;
      const lbl = defLabel(raw, state.lang);
      if (!lbl) return;
      const td = el.closest("td, th");
      const table = el.closest("table");
      const colIdx = td ? td.cellIndex : -1;
      const thTxt = (table && colIdx >= 0 && table.rows[0] && table.rows[0].cells[colIdx])
        ? (table.rows[0].cells[colIdx].textContent || "").toLowerCase()
        : "";
      // Don't double-render localized name inside a dedicated "DefName" column where column 1 already shows the name
      if (td && td.tagName === "TD" && thTxt.includes("defname")) return;
      const isSoleCell = td && td.children.length === 1 && td.textContent.trim() === raw;
      if (isSoleCell) {
        const wrap = document.createElement("span");
        wrap.className = "def-localized";
        wrap.innerHTML = `<strong>${esc(lbl)}</strong><code class="def-sub">${esc(raw)}</code>`;
        el.replaceWith(wrap);
      } else {
        const sp = document.createElement("span");
        sp.className = "def-inline";
        sp.title = raw;
        sp.textContent = lbl;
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
      const view = parts[1] || "home";
      const rest = parts.slice(2).join("/");
      return { lang: state.lang, view, rest };
    }
    return { lang: state.lang, view: parts[0] || "home", rest: parts.slice(1).join("/") };
  }

  function go(view, rest = "") {
    location.hash = `#/${state.lang}/${view}${rest ? "/" + rest : ""}`;
  }

  function updateChrome(activeRoute) {
    const sel = document.getElementById("lang-select");
    if (sel.value !== state.lang) sel.value = state.lang;
    document.getElementById("search-label").textContent = t("search_btn");
    document.getElementById("search-input").placeholder = t("search_ph");
    const navMap = {
      home: [t("nav_home"), `#/${state.lang}/home`],
      addons: [t("nav_addons"), `#/${state.lang}/addons`],
      bestiary: [t("nav_bestiary"), `#/${state.lang}/bestiary`],
      calculator: [t("nav_calc"), `#/${state.lang}/calculator`],
      systems: [t("nav_systems"), `#/${state.lang}/page/RWoM/Systems/Aether_Flow`]
    };
    let topActive = activeRoute.view;
    if (activeRoute.view === "addon") topActive = "addons";
    else if (activeRoute.view === "page" && activeRoute.rest.startsWith("RWoM/Systems/")) topActive = "systems";
    document.querySelectorAll("#topnav a").forEach((a) => {
      const k = a.dataset.nav;
      a.textContent = navMap[k][0];
      a.href = navMap[k][1];
      a.classList.toggle("active", k === topActive);
    });
  }

  function renderSidebar(activeRoute) {
    const sb = document.getElementById("sidebar");
    // Preserve current open/closed toggles & scroll position across re-renders
    sb.querySelectorAll("details.nav-group[data-group]").forEach((det) => {
      state.sidebarOpen[det.dataset.group] = det.open;
    });
    const prevScroll = sb.scrollTop;

    const addons = state.ecosystem?.addons || [];
    const bySec = (sec) => state.pagesMeta.filter((p) => p.section === sec);

    const sysPages = bySec("Systems");
    const worldPages = bySec("World & Factions").concat(bySec("Core")).concat(bySec("Integrations"));
    const clsPages = bySec("Classes").slice(0, 45);

    // Ensure the group containing the active route stays expanded
    if (["home", "addons", "bestiary", "calculator"].includes(activeRoute.view)) {
      state.sidebarOpen.core = true;
    } else if (activeRoute.view === "addon") {
      state.sidebarOpen.addons = true;
    } else if (activeRoute.view === "page") {
      if (sysPages.some((p) => p.id === activeRoute.rest)) state.sidebarOpen.systems = true;
      else if (worldPages.some((p) => p.id === activeRoute.rest)) state.sidebarOpen.world = true;
      else if (clsPages.some((p) => p.id === activeRoute.rest)) state.sidebarOpen.classes = true;
    }

    const group = (key, title, itemsHtml) =>
      `<details class="nav-group" data-group="${key}" ${state.sidebarOpen[key] ? "open" : ""}><summary>${esc(title)}</summary>${itemsHtml}</details>`;

    const coreLinks = [
      `<a href="#/${state.lang}/home" class="${activeRoute.view === "home" ? "active" : ""}">${esc(t("nav_home"))}</a>`,
      `<a href="#/${state.lang}/addons" class="${activeRoute.view === "addons" ? "active" : ""}">${esc(t("nav_addons"))}</a>`,
      `<a href="#/${state.lang}/bestiary" class="${activeRoute.view === "bestiary" ? "active" : ""}">${esc(t("nav_bestiary"))}</a>`,
      `<a href="#/${state.lang}/calculator" class="${activeRoute.view === "calculator" ? "active" : ""}">${esc(t("nav_calc"))}</a>`
    ].join("");

    const sysLinks = sysPages.map((p) => {
      const lbl = (p.titles && p.titles[state.lang]) || p.title;
      const mark = p.localized ? `<span class="nav-ver" style="color:var(--aether);">●</span>` : "";
      return `<a href="#/${state.lang}/page/${p.id}" class="${activeRoute.view === "page" && activeRoute.rest === p.id ? "active" : ""}"><span>${esc(lbl)}</span>${mark}</a>`;
    }).join("");

    const addonLinks = addons.map((a) =>
      `<a href="#/${state.lang}/addon/${a.id}" class="${activeRoute.view === "addon" && activeRoute.rest === a.id ? "active" : ""}">
        <span>${esc(a.id.replace("RWOM-", ""))}</span>
        <span class="nav-ver">${esc(a.about.version || "")}</span>
      </a>`
    ).join("");

    const worldLinks = worldPages.map((p) => {
      const lbl = (p.titles && p.titles[state.lang]) || p.title;
      const mark = p.localized ? `<span class="nav-ver" style="color:var(--aether);">●</span>` : "";
      return `<a href="#/${state.lang}/page/${p.id}" class="${activeRoute.view === "page" && activeRoute.rest === p.id ? "active" : ""}"><span>${esc(lbl)}</span>${mark}</a>`;
    }).join("");

    const clsLinks = clsPages.map((p) => {
      const lbl = (p.titles && p.titles[state.lang]) || p.title;
      return `<a href="#/${state.lang}/page/${p.id}" class="${activeRoute.view === "page" && activeRoute.rest === p.id ? "active" : ""}">${esc(lbl)}</a>`;
    }).join("");

    sb.innerHTML =
      group("core", t("g_core"), coreLinks) +
      group("systems", t("g_systems"), sysLinks) +
      group("addons", t("g_addons"), addonLinks) +
      group("world", t("g_world"), worldLinks) +
      group("classes", t("g_classes"), clsLinks);

    sb.querySelectorAll("details.nav-group[data-group]").forEach((det) => {
      det.addEventListener("toggle", () => {
        state.sidebarOpen[det.dataset.group] = det.open;
      });
    });
    sb.querySelectorAll("a").forEach((a) => a.addEventListener("click", () => sb.classList.remove("open")));

    sb.scrollTop = prevScroll;
    const activeEl = sb.querySelector("a.active");
    if (activeEl) {
      const sRect = sb.getBoundingClientRect();
      const aRect = activeEl.getBoundingClientRect();
      if (aRect.top < sRect.top || aRect.bottom > sRect.bottom) {
        activeEl.scrollIntoView({ block: "nearest" });
      }
    }
  }

  function renderHome() {
    const eco = state.ecosystem;
    const mm = eco.mainMod;
    const bestCount = state.bestiary?.creatures?.length || 0;
    document.getElementById("toc").innerHTML = "";
    document.getElementById("content").innerHTML = `
      <section class="hero">
        <h1>${esc(t("hero_title"))}</h1>
        <p>${esc(t("hero_sub"))}</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="#/${state.lang}/addons">${esc(t("btn_addons"))}</a>
          <a class="btn" href="#/${state.lang}/bestiary">${esc(t("btn_bestiary"))}</a>
          <a class="btn" href="#/${state.lang}/calculator">${esc(t("btn_calc"))}</a>
          <a class="btn" href="https://github.com/kelnmaari/RWoM" target="_blank" rel="noopener">GitHub ↗</a>
          <a class="btn" href="https://discord.gg/H2KPpBn4w6" target="_blank" rel="noopener">Discord ↗</a>
        </div>
      </section>

      <div class="stat-grid">
        <div class="stat-card"><div class="stat-num">${eco.addonCount}</div><div class="stat-lbl">${esc(t("st_addons"))}</div></div>
        <div class="stat-card"><div class="stat-num">${bestCount}</div><div class="stat-lbl">${esc(t("st_bestiary"))}</div></div>
        <div class="stat-card"><div class="stat-num">${mm.counts.AbilityDef}</div><div class="stat-lbl">${esc(t("st_abilities"))}</div></div>
        <div class="stat-card"><div class="stat-num">${mm.counts.BuildingDef}</div><div class="stat-lbl">${esc(t("st_buildings"))}</div></div>
        <div class="stat-card"><div class="stat-num">${mm.counts.ThingDef}</div><div class="stat-lbl">${esc(t("st_items"))}</div></div>
        <div class="stat-card"><div class="stat-num">${mm.counts.RecipeDef}</div><div class="stat-lbl">${esc(t("st_recipes"))}</div></div>
        <div class="stat-card"><div class="stat-num">${eco.integrations.modules.length}</div><div class="stat-lbl">${esc(t("st_compat"))}</div></div>
      </div>

      <h2>${esc(t("addons_title"))}</h2>
      <div class="card-grid">
        ${eco.addons.map(renderAddonCard).join("")}
      </div>

      <p style="margin-top:28px;color:var(--muted);font-size:0.82rem;">
        ${esc(t("synced_at"))} <code>${esc(eco.generatedAt)}</code> ·
        Main <code>${esc(mm.about.version)}</code> · Core <code>${esc(eco.core.about.version)}</code> · Integrations <code>${esc(eco.integrations.about.version)}</code>
      </p>
      ${renderSourcesFooter([
        { label: "RWoM/About/About.xml", url: "https://github.com/kelnmaari/RWoM/blob/main/About/About.xml" },
        { label: "RWOM-Core/About/About.xml", url: "https://github.com/kelnmaari/RWOM-Core/blob/main/About/About.xml" },
        { label: "RWOM-Integrations/About/About.xml", url: "https://github.com/kelnmaari/RWOM-Integrations/blob/main/About/About.xml" },
        { label: "RWoM-Wiki/scripts/extract_data.py", url: "https://github.com/kelnmaari/RWoM-Wiki/blob/main/scripts/extract_data.py" },
        { label: "RWoM-Wiki/data/ecosystem.json", url: "https://github.com/kelnmaari/RWoM-Wiki/blob/main/data/ecosystem.json" }
      ])}
    `;
  }

  function renderAddonCard(a) {
    const img = a.preview ? `<img src="${esc(a.preview)}" alt="${esc(a.about.name)}" loading="lazy" />` : "";
    return `
      <div class="addon-card">
        ${img}
        <div class="addon-card-body">
          <h3><a href="#/${state.lang}/addon/${a.id}">${esc(a.about.name)}</a></h3>
          <div class="addon-meta">
            <span class="badge badge-gold">v${esc(a.about.version || "?")}</span>
            <span class="badge">${a.counts.BuildingDef} bld · ${a.counts.ThingDef} def · ${a.counts.RecipeDef} rec</span>
          </div>
          <div class="addon-meta"><code>${esc(a.about.packageId)}</code></div>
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

  async function renderAddonDetail(addonId) {
    const a = state.ecosystem.addons.find((x) => x.id === addonId);
    if (!a) { renderHome(); return; }
    const overviewId = `Addons/${addonId}/Overview`;
    let overviewPage = null;
    try {
      overviewPage = await loadPage(overviewId, state.lang);
    } catch { overviewPage = null; }

    const isLoc = Boolean(overviewPage && overviewPage.localized && overviewPage.lang === state.lang);
    const overviewHtml = overviewPage ? overviewPage.html : "";
    const overviewNotice = overviewHtml && state.lang !== "en" && !isLoc
      ? `<div class="notice">${esc(t("fallback_note"))}</div>`
      : "";

    const catalogRows = (a.catalog || []).slice(0, 120).map((e) => {
      const locName = (e.labels && (e.labels[state.lang] || e.labels.en)) || defLabel(e.defName) || e.label;
      const locDesc = (e.descriptions && (e.descriptions[state.lang] || e.descriptions.en)) || e.description;
      return `
      <tr>
        <td><span class="badge">${esc(e.kind)}</span></td>
        <td><strong>${esc(capFirst(locName))}</strong><br/><code data-no-hydrate>${esc(e.defName)}</code></td>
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
    (a.sourceFiles || []).forEach((f) => pushSrc({
      label: `${a.id}/${f}`,
      url: `${a.repoUrl || ("https://github.com/kelnmaari/" + a.id)}/blob/main/${f}`
    }));

    const titleText = (isLoc && overviewPage.title) ? overviewPage.title : a.about.name;
    document.getElementById("toc").innerHTML = "";
    document.getElementById("content").innerHTML = `
      <article class="article">
        <h1>${esc(titleText)} <span class="badge badge-gold">v${esc(a.about.version || "?")}</span></h1>
        <p>
          ${esc(t("meta_pkg"))}: <code data-no-hydrate>${esc(a.about.packageId)}</code> ·
          ${esc(t("meta_cs"))}: <code data-no-hydrate>${a.csFiles}</code> ·
          ${esc(t("meta_defs"))}: <code data-no-hydrate>${a.counts.BuildingDef} / ${a.counts.ThingDef} / ${a.counts.RecipeDef} / ${a.counts.PawnKindDef}</code>
        </p>
        ${overviewNotice}${overviewHtml}
        <h2>${esc(t("live_defs"))} (${a.catalogCount})</h2>
        <div class="table-wrap"><table class="wikitable">
          <tr><th>${esc(t("col_type"))}</th><th>${esc(t("col_name"))}</th><th>${esc(t("col_desc"))}</th></tr>
          ${catalogRows || `<tr><td colspan="3">${esc(t("no_defs"))}</td></tr>`}
        </table></div>
        ${renderSourcesFooter(srcItems)}
      </article>
    `;
    const contentEl = document.getElementById("content");
    contentEl.querySelectorAll("a.wikilink").forEach((lnk) => {
      const href = lnk.getAttribute("href") || "";
      lnk.setAttribute("href", href.replace(/^#\/en\//, `#/${state.lang}/`));
    });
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
      return `
        <div class="creature-card">
          <div class="creature-views">
            <img src="${esc(c.sprites.east || "")}" alt="${esc(name)} E" title="East" loading="lazy" />
            <img src="${esc(c.sprites.north || "")}" alt="${esc(name)} N" title="North" loading="lazy" />
            <img src="${esc(c.sprites.south || "")}" alt="${esc(name)} S" title="South" loading="lazy" />
          </div>
          <h3><span>${esc(name)}</span><span class="badge badge-${esc(c.affinity)}">${esc(afLbl(c.affinity))}</span></h3>
          <div class="creature-stats">
            <code>${esc(c.defName)}</code>
            <span class="badge">${esc(rpLbl(c.reproduction))}</span>
            <span>${esc(t("lbl_size"))} ${c.bodySize} · ${esc(t("lbl_draw"))} ${draw}</span>
            <span>HP×${c.healthScale} · ${esc(t("lbl_spd"))} ${c.moveSpeed}</span>
          </div>
          <p class="creature-desc">${esc(desc)}</p>
          <div class="addon-meta"><strong>${esc(t("lbl_biomes"))}:</strong> ${esc(biomes || "fallback only")}</div>
          <div class="addon-meta"><strong>${esc(t("lbl_group"))}:</strong> ${esc(c.wildGroupSize)} · <strong>${esc(t("lbl_drops"))}:</strong> ${[c.meatDef, c.leatherDef, ...Object.keys(c.butcherProducts || {})].filter(Boolean).map((k) => { const dl = defLabel(k); return dl ? `<span class="def-inline" title="${esc(k)}">${esc(dl)}</span>` : `<code>${esc(k)}</code>`; }).join(", ")}</div>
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
    document.querySelectorAll("[data-af]").forEach((b) => b.addEventListener("click", () => {
      state.bfAffinity = b.dataset.af;
      renderBestiary();
    }));
    document.getElementById("bf-repro").addEventListener("change", (e) => {
      state.bfRepro = e.target.value;
      renderBestiary();
    });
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
      // Rewrite wikilinks inside page to preserve active language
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
    } catch (err) {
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
      // Addons first
      for (const a of (state.ecosystem?.addons || [])) {
        const hay = `${a.id} ${a.about.name} ${a.about.packageId}`.toLowerCase();
        if (!ql || hay.includes(ql)) {
          hits.push({ href: `#/${state.lang}/addon/${a.id}`, title: a.about.name, sec: `Addon v${a.about.version}`, desc: a.about.packageId });
        }
      }
      // Bestiary creatures
      for (const c of (state.bestiary?.creatures || [])) {
        const nm = c.labels[state.lang] || c.labels.en || c.defName;
        if (ql && `${nm} ${c.defName} ${c.affinity}`.toLowerCase().includes(ql)) {
          hits.push({ href: `#/${state.lang}/bestiary`, title: nm, sec: `Bestiary · ${c.affinity}`, desc: c.defName });
        }
      }
      // Pages
      for (const p of state.searchIndex) {
        if (!ql && p.s !== "Systems") continue;
        const locTitle = (p.tt && p.tt[state.lang]) || p.t;
        const allTitles = p.tt ? Object.values(p.tt).join(" ") : p.t;
        if (!ql || `${locTitle} ${allTitles} ${p.s} ${p.d} ${p.id}`.toLowerCase().includes(ql)) {
          hits.push({ href: `#/${state.lang}/page/${p.id}`, title: locTitle, sec: p.deep ? `${p.s} ★` : p.s, desc: p.d });
        }
        if (hits.length >= 40) break;
      }
      results.innerHTML = hits.slice(0, 40).map((h) =>
        `<a class="search-hit" href="${h.href}"><span class="badge">${esc(h.sec)}</span><strong>${esc(h.title)}</strong><small>${esc(h.desc)}</small></a>`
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

    const [eco, best, meta, idx, labels] = await Promise.all([
      fetch("data/ecosystem.json").then((r) => r.json()),
      fetch("data/bestiary.json").then((r) => r.json()),
      fetch("data/pages_meta.json").then((r) => r.json()),
      fetch("data/search_index.json").then((r) => r.json()),
      fetch("data/labels.json").then((r) => r.ok ? r.json() : {}).catch(() => ({}))
    ]);
    state.ecosystem = eco;
    state.bestiary = best;
    state.pagesMeta = meta;
    state.searchIndex = idx;
    state.labels = labels;

    setupSearch();
    window.addEventListener("hashchange", route);
    route();
  }

  init().catch((err) => {
    document.getElementById("content").innerHTML = `<div class="notice">Failed to load Wiki data: ${esc(err.message)}</div>`;
  });
})();
