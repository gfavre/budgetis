/*
 * Period tables on phones.
 *
 * Explorer tables put up to three periods side by side (e.g. Budget N, Budget N-1,
 * Actuals N-2), each as a Charges/Revenues pair - eight columns that cannot fit a
 * phone. Below the phone breakpoint we show one period at a time and add a
 * switcher above the first table. Desktop and print are untouched: the CSS only
 * hides cells inside the phone media query.
 *
 * A "period table" is recognised by its first header row: leading cells spanning
 * two rows identify the line (N°, Designation), then each two-column cell is a period.
 */
(() => {
  const VIEW_ATTRIBUTE = "data-period-view";
  const STORAGE_KEY = "budgetis.periodView";
  const SPAN_FOR_PERIOD = 2;
  const SWITCH_CLASS = "period-switch";

  function periodHeaders(table) {
    const firstRow = table.tHead?.rows[0];
    if (!firstRow) return null;
    const cells = Array.from(firstRow.cells);
    const infoCount = cells.findIndex((cell) => cell.colSpan === SPAN_FOR_PERIOD);
    if (infoCount < 1 || !cells.slice(0, infoCount).every((cell) => cell.rowSpan === SPAN_FOR_PERIOD)) {
      return null;
    }
    const periods = cells.slice(infoCount).filter((cell) => cell.colSpan === SPAN_FOR_PERIOD);
    return { infoCount, labels: periods.map((cell) => cell.textContent.trim()) };
  }

  // Logical column of every cell, honouring rowspan/colspan (the HTML table model).
  function tagCells(table, infoCount) {
    const occupied = [];
    Array.from(table.rows).forEach((row, rowIndex) => {
      occupied[rowIndex] = occupied[rowIndex] || [];
      let column = 0;
      Array.from(row.cells).forEach((cell) => {
        while (occupied[rowIndex][column]) column += 1;
        if (column >= infoCount) {
          cell.dataset.period = String(Math.floor((column - infoCount) / SPAN_FOR_PERIOD));
        }
        for (let r = 0; r < cell.rowSpan; r += 1) {
          occupied[rowIndex + r] = occupied[rowIndex + r] || [];
          for (let c = 0; c < cell.colSpan; c += 1) occupied[rowIndex + r][column + c] = true;
        }
        column += cell.colSpan;
      });
    });
    table.classList.add("period-table");
    // N° + Designation: the first column holds account codes.
    if (infoCount > 1) table.classList.add("has-code-column");
  }

  function currentView(periodCount) {
    const stored = Number(sessionStorage.getItem(STORAGE_KEY));
    return Number.isInteger(stored) && stored < periodCount ? stored : 0;
  }

  function setView(index) {
    document.documentElement.setAttribute(VIEW_ATTRIBUTE, String(index));
    sessionStorage.setItem(STORAGE_KEY, String(index));
    document.querySelectorAll(`.${SWITCH_CLASS} button`).forEach((button) => {
      button.setAttribute("aria-pressed", String(Number(button.dataset.period) === index));
    });
  }

  function buildSwitch(labels) {
    const bar = document.createElement("div");
    bar.className = SWITCH_CLASS;
    bar.setAttribute("role", "group");
    bar.setAttribute("aria-label", document.body.dataset.periodSwitchLabel || "");
    labels.forEach((label, index) => {
      const button = document.createElement("button");
      button.type = "button";
      button.dataset.period = String(index);
      button.textContent = label;
      button.addEventListener("click", () => setView(index));
      bar.appendChild(button);
    });
    return bar;
  }

  function init(root) {
    let first = null;
    root.querySelectorAll("table").forEach((table) => {
      if (table.classList.contains("period-table")) return;
      const headers = periodHeaders(table);
      if (!headers) return;
      tagCells(table, headers.infoCount);
      if (!first || headers.labels.length > first.headers.labels.length) first = { table, headers };
    });
    if (!first) return;

    const periodCount = first.headers.labels.length;
    document.querySelectorAll(`.${SWITCH_CLASS}`).forEach((bar) => bar.remove());
    if (periodCount > 1) {
      const firstTable = document.querySelector("table.period-table");
      firstTable.parentNode.insertBefore(buildSwitch(first.headers.labels), firstTable);
    }
    // Always pick a period, even a single one: untagged views would hide every amount.
    setView(currentView(periodCount));
  }

  init(document);
  // Explorer filters swap the whole list through HTMX.
  document.body.addEventListener("htmx:afterSettle", () => init(document));
})();
