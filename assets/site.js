// RoboAssembly site shell: nav + footer on every page, suites rendered from data/suites.json.
(function () {
  const root = document.documentElement.dataset.root || "./";
  const page = document.documentElement.dataset.page || "";
  // every page gets the robot favicon, even one written without the <link> tags
  if (!document.querySelector('link[rel="icon"]')) {
    for (const [rel, href, type] of [["icon", "assets/favicon.svg", "image/svg+xml"], ["icon", "assets/favicon-32.png", "image/png"], ["apple-touch-icon", "assets/apple-touch-icon.png", ""]]) {
      const l = document.createElement("link"); l.rel = rel; l.href = root + href; if (type) l.type = type; document.head.appendChild(l);
    }
  }
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const NAV = [["leaderboard","Leaderboard"],["suites","Suites"],["tasks","Tasks"],["runs","Runs"],["blogs","Blogs"],["contribute","Contribute"]];
  const LOGO = '<svg viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="14" fill="#c2410c"/><circle cx="32" cy="8" r="4" fill="#fff"/><rect x="30.25" y="8" width="3.5" height="9" fill="#fff"/><rect x="12" y="17" width="40" height="30" rx="8" fill="#fff"/><rect x="6" y="26" width="5" height="12" rx="2.5" fill="#fff"/><rect x="53" y="26" width="5" height="12" rx="2.5" fill="#fff"/><circle cx="24" cy="30" r="4.5" fill="#1d2731"/><circle cx="40" cy="30" r="4.5" fill="#1d2731"/><rect x="23" y="39" width="18" height="3.5" rx="1.75" fill="#1d2731"/><rect x="20" y="49" width="24" height="8" rx="3" fill="#fff"/></svg>';
  const GH = '<svg viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>';

  // every page gets the robot favicon, even if its <head> forgot the link
  if (!document.querySelector('link[rel="icon"]')) {
    const l = document.createElement("link"); l.rel = "icon"; l.type = "image/svg+xml"; l.href = root + "assets/favicon.svg";
    document.head.appendChild(l);
  }
  const nav = document.getElementById("site-nav");
  if (nav) nav.innerHTML = `<nav class="nav" aria-label="Main">
      <a class="brand" href="${root}">${LOGO}<span>RoboAssembly</span></a>
      <div class="links">${NAV.map(([k, l]) => `<a href="${root}${k}/"${k === page ? ' aria-current="page"' : ""}>${l}</a>`).join("")}</div>
      <a class="icon-btn" href="https://github.com/Ricardo520nono/roboassembly-dashboard" aria-label="GitHub repository">${GH}</a>
    </nav>`;
  const foot = document.getElementById("site-footer");
  if (foot) foot.textContent = "RoboAssembly · NYU · agent harness for physical assembly";

  // ---- suites page
  const list = document.getElementById("suites");
  if (!list) return;
  fetch(root + "data/suites.json").then(r => r.json()).then(data => {
    const suites = data.suites || [];
    const chips = document.getElementById("filters");
    const filters = [["all", "All"], ...(data.filters || [])];
    let active = "all";
    chips.innerHTML = filters.map(([k, l]) => `<button class="chip" data-f="${esc(k)}" aria-pressed="${k === active}">${esc(l)}</button>`).join("");
    chips.addEventListener("click", e => {
      const b = e.target.closest(".chip"); if (!b) return;
      active = b.dataset.f;
      chips.querySelectorAll(".chip").forEach(c => c.setAttribute("aria-pressed", String(c === b)));
      render();
    });
    function card(s) {
      const thumb = s.image ? `<img src="${root}${esc(s.image)}" alt="" loading="lazy">` : "Scene coming soon";
      const desc = s.description ? `<p class="desc">${esc(s.description)}</p>` : `<p class="desc empty">Description to be added.</p>`;
      const meta = [s.tasks != null ? `${s.tasks} tasks` : null, s.tests != null ? `${s.tests} tests` : null, s.robot].filter(Boolean).join(" · ") || "Tasks to be added";
      const tag = s.href ? "a" : "article";
      return `<${tag} class="card"${s.href ? ` href="${root}${esc(s.href)}"` : ""}>
        <div class="thumb">${thumb}${s.original ? '<span class="badge">RoboAssembly Original</span>' : ""}</div>
        <div class="card-body">
          <div class="card-title"><h3>${esc(s.name)}</h3>${s.original ? '<span class="inline-badge">RoboAssembly Original</span>' : ""}</div>
          ${desc}<div class="meta">${esc(meta)}</div></div></${tag}>`;
    }
    function render() {
      const shown = suites.filter(s => active === "all" || (s.tags || []).includes(active));
      const groups = data.sections || [{ id: "all", title: "Suites" }];
      list.innerHTML = groups.map(g => {
        const items = shown.filter(s => g.id === "all" || s.section === g.id);
        const body = items.length ? `<div class="grid">${items.map(card).join("")}</div>`
                                  : `<div class="empty-state">No suites here yet.</div>`;
        return `<section class="section"><div class="section-head"><h2>${esc(g.title)}</h2><span class="count">${items.length} ${items.length === 1 ? "suite" : "suites"}</span></div>${body}</section>`;
      }).join("");
    }
    render();
  }).catch(() => { list.innerHTML = '<div class="empty-state">Could not load the suite list.</div>'; });
})();
