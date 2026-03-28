---
toc: false
---

```js
import {KpiStrip} from "./components/kpi-strip.js";
import {PipelineChart} from "./components/pipeline-chart.js";
import {createSelect, applyFilters} from "./components/filter-bar.js";
import {formatCurrencyCompact, formatNumber} from "./lib/formatters.js";
import {FONTE_COLORS, REGIAO_COLORS} from "./lib/constants.js";
```

```js
const summary = await FileAttachment("data/processed/summary.json").json();
const geoUf = await FileAttachment("data/processed/geo_uf.json").json();
const pipelineFin = await FileAttachment("data/processed/pipeline_fin.json").json();
const pipelineOgu = await FileAttachment("data/processed/pipeline_ogu.json").json();
```

<div class="dashboard-toolbar">
  <div class="dashboard-toolbar__title">
    <h1>Visão Geral — Novo PAC</h1>
    <p>Acompanhamento consolidado das carteiras OGU e FIN</p>
  </div>
  <div class="dashboard-toolbar__meta">
    Atualizado em ${summary.data_etl ? new Date(summary.data_etl + "T12:00:00Z").toLocaleDateString("pt-BR") : "—"}
  </div>
</div>

```js
display(KpiStrip([
  {
    label: "Total de Contratos",
    value: formatNumber(summary.fin.total + summary.ogu.total),
    pills: [
      {text: `FIN ${formatNumber(summary.fin.total)}`, color: "orange"},
      {text: `OGU ${formatNumber(summary.ogu.total)}`, color: "blue"},
    ],
  },
  {
    label: "Financiamento (FIN)",
    value: formatCurrencyCompact(summary.fin.valor_financiamento_total),
    tone: "fin",
  },
  {
    label: "Repasse (OGU)",
    value: formatCurrencyCompact(summary.ogu.valor_repasse_total),
    tone: "ogu",
  },
  {
    label: "Empenhado (OGU)",
    value: formatCurrencyCompact(summary.ogu.valor_empenhado_total),
    detail: `${((summary.ogu.valor_empenhado_total / summary.ogu.valor_repasse_total) * 100).toFixed(1)}% do repasse`,
  },
  {
    label: "Pago (OGU)",
    value: formatCurrencyCompact(summary.ogu.valor_pago_total),
    detail: `${((summary.ogu.valor_pago_total / summary.ogu.valor_repasse_total) * 100).toFixed(1)}% do repasse`,
  },
  {
    label: "Legado",
    value: formatNumber(summary.legado.total),
    detail: formatCurrencyCompact(summary.legado.valor_repasse_total),
    tone: "legado",
  },
]))
```

```js
const regiaoInput = createSelect([...new Set(geoUf.map(d => d.regiao).filter(Boolean))], {label: "Região", allLabel: "Todas"});
const regiao = Generators.input(regiaoInput);
```

<div class="filter-bar">
  ${regiaoInput}
</div>

```js
const geoFiltered = regiao === "Todas" ? geoUf : geoUf.filter(d => d.regiao === regiao);
```

<div class="grid-two">
  <div class="card">
    <div class="section-heading"><h2>Contratos por UF</h2><p>FIN + OGU empilhados</p></div>

```js
const barData = geoFiltered
  .sort((a, b) => (b.n_fin + b.n_ogu) - (a.n_fin + a.n_ogu))
  .slice(0, 20)
  .flatMap(d => [
    {uf: d.uf, count: d.n_fin, fonte: "FIN"},
    {uf: d.uf, count: d.n_ogu, fonte: "OGU"},
  ]);

display(Plot.plot({
  width: 500,
  height: Math.max(300, barData.length / 2 * 28 + 60),
  marginLeft: 40,
  x: {label: "Quantidade", grid: true},
  y: {label: null, domain: [...new Set(barData.map(d => d.uf))]},
  color: {domain: ["FIN", "OGU"], range: [FONTE_COLORS.FIN, FONTE_COLORS.OGU], legend: true},
  marks: [
    Plot.barX(barData, Plot.stackX({y: "uf", x: "count", fill: "fonte", tip: true})),
    Plot.ruleX([0]),
  ],
}))
```

  </div>
  <div class="card">
    <div class="section-heading"><h2>Valores por UF</h2><p>FIN + OGU (R$)</p></div>

```js
const valData = geoFiltered
  .sort((a, b) => (b.vlr_fin + b.vlr_ogu) - (a.vlr_fin + a.vlr_ogu))
  .slice(0, 20)
  .flatMap(d => [
    {uf: d.uf, valor: d.vlr_fin, fonte: "FIN"},
    {uf: d.uf, valor: d.vlr_ogu, fonte: "OGU"},
  ]);

display(Plot.plot({
  width: 500,
  height: Math.max(300, valData.length / 2 * 28 + 60),
  marginLeft: 40,
  x: {label: "Valor (R$)", grid: true, tickFormat: d => formatCurrencyCompact(d)},
  y: {label: null, domain: [...new Set(valData.map(d => d.uf))]},
  color: {domain: ["FIN", "OGU"], range: [FONTE_COLORS.FIN, FONTE_COLORS.OGU], legend: true},
  marks: [
    Plot.barX(valData, Plot.stackX({y: "uf", x: "valor", fill: "fonte", tip: true})),
    Plot.ruleX([0]),
  ],
}))
```

  </div>
</div>

<div class="grid-two">
  <div class="card">
    <div class="section-heading"><h2>Pipeline FIN</h2><p>Fase dos financiamentos</p></div>

```js
display(PipelineChart(pipelineFin, {width: 500, color: FONTE_COLORS.FIN}))
```

  </div>
  <div class="card">
    <div class="section-heading"><h2>Pipeline OGU</h2><p>Situação das propostas</p></div>

```js
display(PipelineChart(pipelineOgu, {width: 500, color: FONTE_COLORS.OGU}))
```

  </div>
</div>

<div class="card" style="margin-top: 1rem">
  <div class="section-heading"><h2>Comparativo por UF</h2></div>
  <div class="table-wrap">

```js
const tableData = geoFiltered.map(d => ({
  UF: d.uf,
  Região: d.regiao,
  "N. FIN": d.n_fin,
  "Vlr FIN": formatCurrencyCompact(d.vlr_fin),
  "N. OGU": d.n_ogu,
  "Vlr OGU": formatCurrencyCompact(d.vlr_ogu),
  "N. Legado": d.n_legado,
  "Total": d.n_fin + d.n_ogu + d.n_legado,
}));

display(Inputs.table(tableData, {
  sort: "Total",
  reverse: true,
  columns: ["UF", "Região", "N. FIN", "Vlr FIN", "N. OGU", "Vlr OGU", "N. Legado", "Total"],
}))
```

  </div>
</div>
