---
toc: false
---

```js
import {KpiStrip} from "./components/kpi-strip.js";
import {PipelineChart} from "./components/pipeline-chart.js";
import {PortfolioTable} from "./components/portfolio-table.js";
import {createSelect, createSearch, applyFilters} from "./components/filter-bar.js";
import {formatCurrency, formatCurrencyCompact, formatNumber, formatPercent, formatDate} from "./lib/formatters.js";
```

```js
const legado = await FileAttachment("data/processed/legado.json").json();
const summary = await FileAttachment("data/processed/summary.json").json();
```

<div class="dashboard-toolbar">
  <div class="dashboard-toolbar__title">
    <h1>Contratos Legados</h1>
    <p>Contratos migrados (2007–2019) — acompanhamento de execução</p>
  </div>
</div>

```js
const prcMedio = legado.filter(d => d.prc_fisico_realizado != null).length > 0
  ? d3.mean(legado.filter(d => d.prc_fisico_realizado != null), d => d.prc_fisico_realizado)
  : 0;

display(KpiStrip([
  {label: "Total Legado", value: formatNumber(summary.legado.total), tone: "legado"},
  {label: "Valor Repasse Total", value: formatCurrencyCompact(summary.legado.valor_repasse_total)},
  {label: "Valor Desembolsado", value: formatCurrencyCompact(summary.legado.valor_desbloqueado_total), detail: `${((summary.legado.valor_desbloqueado_total / summary.legado.valor_repasse_total) * 100).toFixed(1)}%`},
  {label: "% Físico Médio", value: `${prcMedio.toFixed(1)}%`},
]))
```

```js
const ufs = [...new Set(legado.map(d => d.uf).filter(Boolean))].sort();
const situacoes = [...new Set(legado.map(d => d.situacao_obra_casa_civil).filter(Boolean))].sort();
const modalidades = [...new Set(legado.map(d => d.modalidade).filter(Boolean))].sort();
const sitContratos = [...new Set(legado.map(d => d.situacao_contrato).filter(Boolean))].sort();

const ufInput = createSelect(ufs, {label: "UF", allLabel: "Todas"});
const sitObraInput = createSelect(situacoes, {label: "Sit. Obra", allLabel: "Todas"});
const modalidadeInput = createSelect(modalidades, {label: "Modalidade", allLabel: "Todas"});
const sitContratoInput = createSelect(sitContratos, {label: "Sit. Contrato", allLabel: "Todas"});
const buscaInput = createSearch({placeholder: "Município, operação..."});

const uf = Generators.input(ufInput);
const sitObra = Generators.input(sitObraInput);
const modalidade = Generators.input(modalidadeInput);
const sitContrato = Generators.input(sitContratoInput);
const busca = Generators.input(buscaInput);
```

<div class="filter-bar">
  ${ufInput}
  ${sitObraInput}
  ${modalidadeInput}
  ${sitContratoInput}
  ${buscaInput}
</div>

```js
const filtered = applyFilters(legado, {uf, situacao_obra_casa_civil: sitObra, modalidade, situacao_contrato: sitContrato}, busca, ["municipio", "uf", "operacao", "recebedor", "objeto"]);
```

<div class="grid-two">
  <div class="card">
    <div class="section-heading"><h2>Situação da Obra</h2></div>

```js
const sitData = d3.rollups(filtered, v => ({count: v.length, valor: d3.sum(v, d => d.valor_repasse_emprestimo || 0)}), d => d.situacao_obra_casa_civil || "Sem status")
  .map(([fase, v]) => ({fase, ...v}))
  .sort((a, b) => b.count - a.count);

const sitColors = {
  "Obra concluída": "#2e7d32",
  "Em execução": "#1565c0",
  "Paralisada": "#e53935",
  "Não iniciada": "#757575",
};

display(PipelineChart(sitData, {
  width: 500,
  color: d => sitColors[d] || "#9e9e9e",
  marginLeft: 180,
}))
```

  </div>
  <div class="card">
    <div class="section-heading"><h2>Distribuição % Físico Realizado</h2></div>

```js
const prcData = filtered.filter(d => d.prc_fisico_realizado != null);

display(prcData.length > 0 ? Plot.plot({
  width: 500,
  height: 280,
  x: {label: "% Físico Realizado", domain: [0, 100]},
  y: {label: "Contratos", grid: true},
  marks: [
    Plot.rectY(prcData, Plot.binX({y: "count"}, {x: "prc_fisico_realizado", interval: 10, fill: "#7a7a7a", tip: true})),
    Plot.ruleY([0]),
  ],
}) : html`<p style="color:var(--theme-foreground-muted)">Sem dados de % físico.</p>`)
```

  </div>
</div>

<div class="card" style="margin-top: 1rem">
  <div class="section-heading"><h2>% Físico vs Valor Desembolsado</h2><p>Tamanho do ponto = valor total do contrato</p></div>

```js
const scatterData = filtered.filter(d => d.prc_fisico_realizado != null && d.valor_desbloqueado != null);

display(scatterData.length > 0 ? Plot.plot({
  width,
  height: 400,
  x: {label: "% Físico Realizado", domain: [0, 100]},
  y: {label: "Valor Desembolsado (R$)", grid: true, tickFormat: d => formatCurrencyCompact(d)},
  r: {range: [3, 30]},
  marks: [
    Plot.dot(scatterData, {
      x: "prc_fisico_realizado",
      y: "valor_desbloqueado",
      r: "valor_repasse_emprestimo",
      fill: d => {
        const s = d.situacao_obra_casa_civil;
        return sitColors[s] || "#9e9e9e";
      },
      fillOpacity: 0.6,
      stroke: "currentColor",
      strokeWidth: 0.5,
      tip: true,
      title: d => `${d.municipio}/${d.uf}\n${d.situacao_obra_casa_civil}\n% Físico: ${d.prc_fisico_realizado?.toFixed(1)}%\nDesembolsado: ${formatCurrencyCompact(d.valor_desbloqueado)}`,
    }),
  ],
}) : html`<p style="color:var(--theme-foreground-muted)">Sem dados para scatter.</p>`)
```

</div>

```js
const cols = [
  {key: "operacao", label: "Operação", monospace: true, nowrap: true},
  {key: "municipio", label: "Município", maxWidth: "180px"},
  {key: "uf", label: "UF", width: "50px"},
  {key: "objeto", label: "Objeto", maxWidth: "250px"},
  {key: "modalidade", label: "Modalidade", maxWidth: "160px"},
  {key: "situacao_obra_casa_civil", label: "Sit. Obra", pill: true},
  {key: "prc_fisico_realizado", label: "% Físico", align: "right", format: v => v != null ? `${Number(v).toFixed(1)}%` : "—"},
  {key: "valor_repasse_emprestimo", label: "Repasse", align: "right", format: v => formatCurrencyCompact(v)},
  {key: "valor_desbloqueado", label: "Desembolsado", align: "right", format: v => formatCurrencyCompact(v)},
  {key: "situacao_contrato", label: "Sit. Contrato", maxWidth: "140px"},
];

display(PortfolioTable(filtered, cols))
```
