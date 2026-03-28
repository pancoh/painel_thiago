import {html} from "npm:htl";
import {situacaoStyle} from "../lib/constants.js";

/**
 * Tabela paginada com ordenação por coluna.
 * @param {object[]} data — array de dados filtrados
 * @param {Array<{key, label, align?, format?, width?, pill?}>} columns — definição de colunas
 * @param {object} options
 */
export function PortfolioTable(data, columns, {pageSize = 50, title = ""} = {}) {
  let sortCol = null;
  let sortAsc = true;
  let currentPage = 0;

  const shell = document.createElement("div");
  shell.className = "table-shell";

  function getSorted() {
    if (!sortCol) return data;
    const col = columns.find(c => c.key === sortCol);
    if (!col) return data;
    const arr = [...data];
    arr.sort((a, b) => {
      let va = a[col.key];
      let vb = b[col.key];
      if (va == null) va = "";
      if (vb == null) vb = "";
      if (typeof va === "number" && typeof vb === "number") {
        return sortAsc ? va - vb : vb - va;
      }
      va = String(va).toLowerCase();
      vb = String(vb).toLowerCase();
      return sortAsc ? va.localeCompare(vb, "pt-BR") : vb.localeCompare(va, "pt-BR");
    });
    return arr;
  }

  function render() {
    const sorted = getSorted();
    const totalPages = Math.ceil(sorted.length / pageSize);
    if (currentPage >= totalPages) currentPage = Math.max(0, totalPages - 1);
    const start = currentPage * pageSize;
    const page = sorted.slice(start, start + pageSize);

    shell.innerHTML = "";

    // Summary
    const summary = document.createElement("div");
    summary.className = "table-pagination";
    summary.innerHTML = `<span class="table-pagination__summary">${data.length.toLocaleString("pt-BR")} registro${data.length !== 1 ? "s" : ""}</span>`;
    shell.appendChild(summary);

    // Table
    const wrap = document.createElement("div");
    wrap.className = "table-wrap";

    const table = document.createElement("table");
    table.className = "data-table";

    // Header
    const thead = document.createElement("thead");
    const headerRow = document.createElement("tr");
    for (const col of columns) {
      const th = document.createElement("th");
      if (col.align) th.style.textAlign = col.align;
      if (col.width) th.style.width = col.width;
      th.style.cursor = "pointer";
      th.style.userSelect = "none";

      const arrow = sortCol === col.key ? (sortAsc ? " ↑" : " ↓") : " ↕";
      th.textContent = col.label + arrow;
      th.addEventListener("click", () => {
        if (sortCol === col.key) {
          sortAsc = !sortAsc;
        } else {
          sortCol = col.key;
          sortAsc = typeof data[0]?.[col.key] === "number" ? false : true;
        }
        currentPage = 0;
        render();
      });
      headerRow.appendChild(th);
    }
    thead.appendChild(headerRow);
    table.appendChild(thead);

    // Body
    const tbody = document.createElement("tbody");
    for (const row of page) {
      const tr = document.createElement("tr");
      for (const col of columns) {
        const td = document.createElement("td");
        if (col.align) td.style.textAlign = col.align;
        const raw = row[col.key];

        if (col.pill) {
          const style = typeof col.pill === "function" ? col.pill(raw, row) : situacaoStyle(raw);
          const span = document.createElement("span");
          span.className = "status-pill";
          span.style.background = style.bg;
          span.style.color = style.color;
          span.style.borderColor = style.border;
          span.textContent = raw ?? "—";
          td.appendChild(span);
        } else {
          td.textContent = col.format ? col.format(raw, row) : (raw ?? "—");
        }

        if (col.monospace) { td.style.fontFamily = "monospace"; td.style.fontSize = "0.82rem"; }
        if (col.nowrap) td.style.whiteSpace = "nowrap";
        if (col.maxWidth) {
          td.style.maxWidth = col.maxWidth;
          td.style.overflow = "hidden";
          td.style.textOverflow = "ellipsis";
          td.style.whiteSpace = "nowrap";
        }
        tr.appendChild(td);
      }
      tbody.appendChild(tr);
    }
    table.appendChild(tbody);
    wrap.appendChild(table);
    shell.appendChild(wrap);

    // Pagination
    if (totalPages > 1) {
      const pag = document.createElement("div");
      pag.className = "table-pagination";

      const info = document.createElement("span");
      info.className = "table-pagination__summary";
      info.textContent = `${start + 1}–${Math.min(start + pageSize, sorted.length)} de ${sorted.length.toLocaleString("pt-BR")}`;
      pag.appendChild(info);

      const nav = document.createElement("div");
      nav.className = "table-pagination__actions";

      function addBtn(label, targetPage, disabled) {
        const btn = document.createElement("button");
        btn.className = "table-pagination__button";
        btn.textContent = label;
        btn.disabled = disabled;
        btn.addEventListener("click", () => { currentPage = targetPage; render(); shell.scrollIntoView({behavior: "smooth", block: "start"}); });
        nav.appendChild(btn);
      }

      addBtn("«", 0, currentPage === 0);
      addBtn("‹", currentPage - 1, currentPage === 0);

      const maxVisible = 7;
      let sp = Math.max(0, currentPage - Math.floor(maxVisible / 2));
      let ep = Math.min(totalPages - 1, sp + maxVisible - 1);
      if (ep - sp < maxVisible - 1) sp = Math.max(0, ep - maxVisible + 1);

      for (let i = sp; i <= ep; i++) {
        const btn = document.createElement("button");
        btn.className = "table-pagination__button";
        btn.textContent = String(i + 1);
        if (i === currentPage) btn.dataset.active = "true";
        btn.addEventListener("click", () => { currentPage = i; render(); });
        nav.appendChild(btn);
      }

      addBtn("›", currentPage + 1, currentPage >= totalPages - 1);
      addBtn("»", totalPages - 1, currentPage >= totalPages - 1);
      pag.appendChild(nav);
      shell.appendChild(pag);
    }
  }

  render();

  shell._update = (newData) => { data = newData; currentPage = 0; sortCol = null; render(); };
  return shell;
}
