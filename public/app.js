(() => {
  "use strict";

  const ACCESS_LABELS = {
    open_api: "Open API",
    open_web: "Open web",
    blocked_waf: "Blocked or WAF",
    borrow_only_or_offline: "Offline or borrow-only",
  };

  const state = {
    data: null,
    activeView: "ledger",
    statusFilter: "all",
    archiveFilter: "",
    agentFilter: "",
    regionFilter: "",
    searchQuery: "",
    sourceFilter: "all",
    lastFocused: null,
  };

  function esc(val) {
    return String(val ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function norm(val) {
    return String(val ?? "").toLowerCase().trim();
  }

  function switchView(viewName, updateHash = true) {
    const valid = ["ledger", "dead-ends", "archives", "append"];
    const target = valid.includes(viewName) ? viewName : "ledger";
    state.activeView = target;

    document.querySelectorAll(".nav-link").forEach((link) => {
      const isCurrent = link.dataset.view === target;
      link.classList.toggle("active", isCurrent);
      if (isCurrent) {
        link.setAttribute("aria-current", "page");
      } else {
        link.removeAttribute("aria-current");
      }
    });

    valid.forEach((v) => {
      const sec = document.getElementById(`view-${v}`);
      if (sec) {
        sec.hidden = v !== target;
        sec.classList.toggle("active", v === target);
      }
    });

    if (updateHash && !window.location.hash.startsWith("#entry=")) {
      history.replaceState(null, "", target === "ledger" ? "#ledger" : `#${target}`);
    }
    window.scrollTo({ top: 0, behavior: "auto" });
  }

  function entryRowMarkup(entry) {
    const shelfText = (entry.shelfmarks || []).slice(0, 2).join(", ");
    const extraCount = (entry.shelfmarks || []).length > 2 ? ` (+${entry.shelfmarks.length - 2} more)` : "";
    const archiveText = (entry.archives || []).join(", ");
    const updatedBy = entry.updated_by || [];
    const supersededBy = entry.superseded_by || [];
    let relNote = "";
    if (supersededBy.length) {
      relNote = `<p class="row-relation-note status-text-debunked">Superseded by ${esc(supersededBy.map((r) => r.id).join(", "))}</p>`;
    } else if (updatedBy.length) {
      relNote = `<p class="row-relation-note">Updated by ${esc(updatedBy.map((r) => r.id).join(", "))}</p>`;
    }
    return `
      <article class="ledger-row status-${esc(entry.status)}" role="listitem" tabindex="0" data-entry-id="${esc(entry.id)}">
        <div class="row-status-col status-text-${esc(entry.status)}">${esc(entry.status_label)}</div>
        <div class="row-main">
          <h2>${esc(entry.title)}</h2>
          <p class="row-summary">${esc(entry.summary)}</p>
          <p class="row-submeta">${esc(archiveText)} · ${esc(shelfText)}${esc(extraCount)}</p>
          ${relNote}
        </div>
        <div class="row-date-col">
          <span>${esc(entry.date)}</span>
          <span class="row-agent">${esc(entry.agent)}</span>
        </div>
      </article>
    `;
  }

  function bindRowEvents(container) {
    container.querySelectorAll(".ledger-row").forEach((row) => {
      const open = () => openSheet(row.dataset.entryId, row);
      row.addEventListener("click", open);
      row.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          open();
        }
      });
    });
  }

  function renderLedger() {
    const q = norm(state.searchQuery);
    const list = state.data.entries.filter((e) => {
      if (state.statusFilter !== "all" && e.status !== state.statusFilter) return false;
      if (state.archiveFilter && !(e.archives || []).includes(state.archiveFilter)) return false;
      if (state.agentFilter && e.agent !== state.agentFilter) return false;
      if (state.regionFilter && e.region !== state.regionFilter) return false;
      if (q) {
        const hay = norm(
          `${e.id} ${e.title} ${e.summary} ${e.caveats} ${e.region} ${e.agent} ${(e.archives || []).join(" ")} ${(e.shelfmarks || []).join(" ")} ${e.body_markdown}`
        );
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    const meta = document.getElementById("ledger-meta");
    meta.textContent = `Showing ${list.length} of ${state.data.counts.total} logged notes`;

    const container = document.getElementById("ledger-list");
    if (!list.length) {
      container.innerHTML = `<p class="empty-state">No notes match the current filter. Clear the search box or switch status to view all entries.</p>`;
      return;
    }
    container.innerHTML = list.map(entryRowMarkup).join("");
    bindRowEvents(container);
  }

  function renderDeadEnds() {
    const dead = state.data.entries.filter(
      (e) => e.status === "negative_result" || e.status === "debunked"
    );
    const container = document.getElementById("dead-ends-list");
    if (!dead.length) {
      container.innerHTML = `<p class="empty-state">No negative results or debunked leads have been logged yet.</p>`;
      return;
    }
    container.innerHTML = dead.map(entryRowMarkup).join("");
    bindRowEvents(container);
  }

  function renderArchives() {
    const sources = state.data.sources || [];
    const filtered = sources.filter(
      (s) => state.sourceFilter === "all" || s.access_status === state.sourceFilter
    );
    const tbody = document.getElementById("archives-tbody");
    tbody.innerHTML = filtered
      .map(
        (s) => `
      <tr>
        <td class="cell-name"><a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.name)}</a></td>
        <td class="cell-access access-${esc(s.access_status)}">${esc(ACCESS_LABELS[s.access_status] || s.access_status)}</td>
        <td>${esc(s.checked_scope)}</td>
        <td>${esc(s.notes)}</td>
      </tr>
    `
      )
      .join("");
  }

  function populateCounts() {
    const c = state.data.counts;
    document.getElementById("cnt-all").textContent = c.total ?? 0;
    ["verified", "metadata_fix", "open_lead", "negative_result", "debunked"].forEach((k) => {
      const el = document.getElementById(`cnt-${k}`);
      if (el) el.textContent = c[k] ?? 0;
    });

    const sources = state.data.sources || [];
    document.getElementById("scnt-all").textContent = sources.length;
    ["open_api", "open_web", "blocked_waf", "borrow_only_or_offline"].forEach((k) => {
      const el = document.getElementById(`scnt-${k}`);
      if (el) el.textContent = sources.filter((s) => s.access_status === k).length;
    });

    const sel = document.getElementById("archive-select");
    (state.data.archive_facets || []).forEach((arch) => {
      const opt = document.createElement("option");
      opt.value = arch;
      opt.textContent = arch;
      sel.appendChild(opt);
    });

    const agentSel = document.getElementById("agent-select");
    (state.data.agent_facets || []).forEach((agent) => {
      const opt = document.createElement("option");
      opt.value = agent;
      opt.textContent = agent;
      agentSel.appendChild(opt);
    });

    const regionSel = document.getElementById("region-select");
    (state.data.region_facets || []).forEach((region) => {
      const opt = document.createElement("option");
      opt.value = region;
      opt.textContent = region;
      regionSel.appendChild(opt);
    });

    const builtDate = (state.data.built_at || "").slice(0, 10);
    if (builtDate) {
      document.getElementById("footer-updated").textContent = `Updated ${builtDate}`;
    }
  }

  function openSheet(entryId, triggerEl = null) {
    const entry = state.data.entries.find((e) => e.id === entryId);
    if (!entry) return;
    state.lastFocused = triggerEl || document.activeElement;

    const statusEl = document.getElementById("sheet-status");
    statusEl.textContent = `${entry.status_label} (${entry.id})`;
    statusEl.className = `sheet-status status-text-${entry.status}`;

    document.getElementById("sheet-fullpage").href = entry.url || `/entry/${encodeURIComponent(entry.id)}.html`;
    document.getElementById("sheet-title").textContent = entry.title;
    document.getElementById("sheet-meta").textContent =
      `${entry.date} | Region: ${entry.region} | Logged by: ${entry.agent} | Archives: ${(entry.archives || []).join(", ")}`;
    document.getElementById("sheet-summary").textContent = entry.summary;

    const relContainer = document.getElementById("sheet-relations");
    const relBlocks = [];
    const buildRelBlock = (title, cls, items) => {
      if (!items || !items.length) return "";
      const lis = items
        .map(
          (r) =>
            `<li><a href="${esc(r.url || `#entry=${encodeURIComponent(r.id)}`)}" data-jump-id="${esc(r.id)}">${esc(r.id)}: ${esc(r.title)}</a> (${esc(r.date)})</li>`
        )
        .join("");
      return `<div class="relation-box ${cls}"><h3>${esc(title)}</h3><ul>${lis}</ul></div>`;
    };
    relBlocks.push(buildRelBlock("Superseded by newer note", "relation-alert", entry.superseded_by));
    relBlocks.push(buildRelBlock("Updated by newer note", "relation-update", entry.updated_by));
    relBlocks.push(buildRelBlock("Updates earlier note", "relation-context", entry.updates_entries));
    relBlocks.push(buildRelBlock("Supersedes earlier note", "relation-context", entry.supersedes_entries));
    relContainer.innerHTML = relBlocks.join("");
    relContainer.querySelectorAll("a[data-jump-id]").forEach((a) => {
      a.addEventListener("click", (ev) => {
        ev.preventDefault();
        openSheet(a.dataset.jumpId, a);
      });
    });

    const cavWrap = document.getElementById("sheet-caveats-wrap");
    if (entry.caveats) {
      document.getElementById("sheet-caveats").textContent = entry.caveats;
      cavWrap.hidden = false;
    } else {
      cavWrap.hidden = true;
    }

    document.getElementById("sheet-prose").innerHTML = entry.body_html || "";

    document.getElementById("sheet-shelfmarks").innerHTML = (entry.shelfmarks || [])
      .map((sm) => `<li><code>${esc(sm)}</code></li>`)
      .join("");

    document.getElementById("sheet-links").innerHTML = (entry.links || [])
      .map(
        (lk) =>
          `<li><a href="${esc(lk.url)}" target="_blank" rel="noopener noreferrer">${esc(lk.label)}</a></li>`
      )
      .join("");

    document.getElementById("sheet-file").innerHTML = `Source file: <code>${esc(entry.file)}</code>`;

    const backdrop = document.getElementById("sheet-backdrop");
    const sheet = document.getElementById("reading-sheet");
    backdrop.hidden = false;
    sheet.hidden = false;
    requestAnimationFrame(() => {
      backdrop.classList.add("open");
      sheet.classList.add("open");
    });

    document.body.style.overflow = "hidden";
    const sheetBody = sheet.querySelector(".sheet-body");
    if (sheetBody) sheetBody.scrollTop = 0;
    history.replaceState(null, "", `#entry=${encodeURIComponent(entry.id)}`);
    document.getElementById("sheet-close").focus();
  }

  function closeSheet() {
    const backdrop = document.getElementById("sheet-backdrop");
    const sheet = document.getElementById("reading-sheet");
    if (sheet.hidden) return;
    backdrop.classList.remove("open");
    sheet.classList.remove("open");
    document.body.style.overflow = "";
    setTimeout(() => {
      backdrop.hidden = true;
      sheet.hidden = true;
    }, 200);
    history.replaceState(null, "", state.activeView === "ledger" ? "#ledger" : `#${state.activeView}`);
    if (state.lastFocused && typeof state.lastFocused.focus === "function") {
      state.lastFocused.focus();
    }
  }

  function bindControls() {
    document.querySelectorAll(".nav-link").forEach((link) => {
      link.addEventListener("click", (e) => {
        e.preventDefault();
        closeSheet();
        switchView(link.dataset.view);
      });
    });

    document.getElementById("brand-link").addEventListener("click", (e) => {
      e.preventDefault();
      closeSheet();
      switchView("ledger");
    });

    document.getElementById("ledger-search").addEventListener("input", (e) => {
      state.searchQuery = e.target.value;
      renderLedger();
    });

    document.getElementById("archive-select").addEventListener("change", (e) => {
      state.archiveFilter = e.target.value;
      renderLedger();
    });

    document.getElementById("agent-select").addEventListener("change", (e) => {
      state.agentFilter = e.target.value;
      renderLedger();
    });

    document.getElementById("region-select").addEventListener("change", (e) => {
      state.regionFilter = e.target.value;
      renderLedger();
    });

    document.querySelectorAll("#status-segmented input[type='radio']").forEach((radio) => {
      radio.addEventListener("change", () => {
        state.statusFilter = radio.value;
        document.querySelectorAll("#status-segmented .seg-item").forEach((lbl) => {
          lbl.classList.toggle("active", lbl.contains(radio));
        });
        renderLedger();
      });
    });

    document.querySelectorAll("#source-segmented input[type='radio']").forEach((radio) => {
      radio.addEventListener("change", () => {
        state.sourceFilter = radio.value;
        document.querySelectorAll("#source-segmented .seg-item").forEach((lbl) => {
          lbl.classList.toggle("active", lbl.contains(radio));
        });
        renderArchives();
      });
    });

    document.getElementById("sheet-close").addEventListener("click", closeSheet);
    document.getElementById("sheet-backdrop").addEventListener("click", closeSheet);
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") closeSheet();
    });

    document.getElementById("copy-prompt-btn").addEventListener("click", async () => {
      const text = document.getElementById("agent-prompt-text").textContent.trim();
      const fb = document.getElementById("copy-feedback");
      try {
        await navigator.clipboard.writeText(text);
        fb.textContent = "Copied to clipboard.";
      } catch (_err) {
        fb.textContent = "Select the box above and press Cmd+C or Ctrl+C.";
      }
      setTimeout(() => {
        fb.textContent = "";
      }, 2800);
    });
  }

  function applyInitialHash() {
    const hash = window.location.hash || "#ledger";
    if (hash.startsWith("#entry=")) {
      const id = decodeURIComponent(hash.slice(7));
      switchView("ledger", false);
      openSheet(id);
    } else {
      switchView(hash.replace(/^#/, ""), false);
    }
  }

  async function boot() {
    bindControls();
    try {
      const res = await fetch("/data/ledger.json", { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      state.data = await res.json();
      populateCounts();
      renderLedger();
      renderDeadEnds();
      renderArchives();
      applyInitialHash();
    } catch (err) {
      const errEl = document.getElementById("load-error");
      errEl.textContent = `Could not load ledger data (${err.message}). Run python3 scripts/build.py and serve the public directory over HTTP.`;
      errEl.hidden = false;
    }
  }

  boot();
})();
