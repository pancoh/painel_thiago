import {html} from "npm:htl";

/**
 * Renderiza uma faixa de KPIs.
 * @param {Array<{label, value, detail?, tone?, pills?}>} cards
 */
export function KpiStrip(cards) {
  return html`<div class="metrics-grid">
    ${cards.map(c => html`
      <div class="metric-card ${c.tone ? `tone-${c.tone}` : ""}">
        <p class="metric-label">${c.label}</p>
        <strong class="metric-value">${c.value}</strong>
        ${c.detail ? html`<p class="metric-detail">${c.detail}</p>` : ""}
        ${c.pills ? html`<div class="metric-pills-row">
          ${c.pills.map(p => html`<span class="metric-pill metric-pill--${p.color}">${p.text}</span>`)}
        </div>` : ""}
      </div>
    `)}
  </div>`;
}
