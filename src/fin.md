---
toc: false
---

```js
import {KpiStrip} from "./components/kpi-strip.js";
import {PipelineChart} from "./components/pipeline-chart.js";
import {PortfolioTable} from "./components/portfolio-table.js";
import {createSelect, createSearch, applyFilters} from "./components/filter-bar.js";
import {formatCurrency, formatCurrencyCompact, formatNumber, formatDate} from "./lib/formatters.js";
import {FONTE_COLORS} from "./lib/constants.js";
```

```js
const fin = await FileAttachment("data/processed/fin.json").json();
const pipelineFin = await FileAttachment("data/processed/pipeline_fin.json").json();
const summary = await FileAttachment("data/processed/summary.json").json();
```

<div class="dashboard-toolbar">
  <div class="dashboard-toolbar__title">
    <h1>FIN — Financiamentos</h1>
    <p>Contratos de financiamento CAIXA (fonte FIN)</p>
  </div>
  <div class="dashboard-toolbar__meta">
    Atualizado em ${summary.data_etl ? new Date(summary.data_etl + "T12:00:00Z").toLocaleDateString("pt-BR") : "—"}
  </div>
</div>

```js
display(KpiStrip([
  {label: "Total de Contratos", value: formatNumber(summary.fin.total), tone: "fin"},
  {label: "Valor Financiamento", value: formatCurrencyCompact(summary.fin.valor_financiamento_total)},
  {label: "Valor Contrapartida", value: formatCurrencyCompact(summary.fin.valor_contrapartida_total)},
  {label: "Contratos Assinados", value: formatNumber(summary.fin.com_assinatura), detail: `de ${summary.fin.total} (${((summary.fin.com_assinatura / summary.fin.total) * 100).toFixed(1)}%)`},
]))
```

```js
const ufs = [...new Set(fin.map(d => d.uf).filter(Boolean))].sort();
const eixos = [...new Set(fin.map(d => d.eixo).filter(Boolean))].sort();
const subeixos = [...new Set(fin.map(d => d.subeixo).filter(Boolean))].sort();
const secretarias = [...new Set(fin.map(d => d.secretaria).filter(Boolean))].sort();
const modalidades = [...new Set(fin.map(d => d.modalidade).filter(Boolean))].sort();
const fases = [...new Set(fin.map(d => d.fase_status).filter(Boolean))].sort();

const ufInput = createSelect(ufs, {label: "UF", allLabel: "Todas"});
const eixoInput = createSelect(eixos, {label: "Eixo", allLabel: "Todos"});
const subeixoInput = createSelect(subeixos, {label: "Sub-eixo", allLabel: "Todos"});
const secretariaInput = createSelect(secretarias, {label: "Secretaria", allLabel: "Todas"});
const modalidadeInput = createSelect(modalidades, {label: "Modalidade", allLabel: "Todas"});
const faseInput = createSelect(fases, {label: "Fase", allLabel: "Todas"});
const buscaInput = createSearch({label: "Buscar", placeholder: "Município, proposta..."});

const uf = Generators.input(ufInput);
const eixo = Generators.input(eixoInput);
const subeixo = Generators.input(subeixoInput);
const secretaria = Generators.input(secretariaInput);
const modalidade = Generators.input(modalidadeInput);
const fase = Generators.input(faseInput);
const busca = Generators.input(buscaInput);
```

<div class="filter-bar">
  ${ufInput}
  ${secretariaInput}
  ${eixoInput}
  ${subeixoInput}
  ${modalidadeInput}
  ${faseInput}
  ${buscaInput}
</div>

```js
const filtered = applyFilters(fin, {uf, eixo, subeixo, secretaria, modalidade, fase_status: fase}, busca, ["municipio", "uf", "proposta", "proponente"]);
```

<div class="grid-two">
  <div class="card">
    <div class="section-heading"><h2>Pipeline — Fase dos Contratos</h2></div>

```js
const pipeData = d3.rollups(filtered, v => ({count: v.length, valor: d3.sum(v, d => d.valor_financiamento || 0)}), d => d.fase_status || "Sem status")
  .map(([fase, v]) => ({fase, ...v}))
  .sort((a, b) => b.count - a.count);

display(PipelineChart(pipeData, {width: 500, color: FONTE_COLORS.FIN}))
```

  </div>
  <div class="card">
    <div class="section-heading"><h2>Contratos assinados por mês</h2></div>

```js
const signed = filtered.filter(d => d.data_assinatura);
display(signed.length > 0 ? Plot.plot({
  width: 500,
  height: 300,
  x: {label: "Data de assinatura", type: "utc"},
  y: {label: "Contratos", grid: true},
  marks: [
    Plot.rectY(signed, Plot.binX({y: "count"}, {x: d => new Date(d.data_assinatura), interval: "month", fill: FONTE_COLORS.FIN, tip: true})),
    Plot.ruleY([0]),
  ],
}) : html`<p style="color:var(--theme-foreground-muted)">Nenhum contrato assinado no filtro atual.</p>`)
```

  </div>
</div>

<div class="grid-two">
  <div class="card">
    <div class="section-heading"><h2>Distribuição CAPAG</h2></div>

```js
const capagData = d3.rollups(filtered, v => v.length, d => d.capag || "Sem CAPAG")
  .map(([capag, count]) => ({capag, count}))
  .sort((a, b) => b.count - a.count);

display(Plot.plot({
  width: 500,
  height: 240,
  marginLeft: 80,
  x: {label: "Quantidade", grid: true},
  y: {label: null},
  marks: [
    Plot.barX(capagData, {y: "capag", x: "count", fill: FONTE_COLORS.FIN, tip: true}),
    Plot.text(capagData, {y: "capag", x: "count", text: d => String(d.count), dx: 4, textAnchor: "start", fontSize: 11}),
    Plot.ruleX([0]),
  ],
}))
```

  </div>
  <div class="card">
    <div class="section-heading"><h2>Valores por Secretaria</h2></div>

```js
const secData = d3.rollups(filtered, v => ({count: v.length, valor: d3.sum(v, d => d.valor_financiamento || 0)}), d => d.secretaria || "Sem secretaria")
  .map(([sec, v]) => ({secretaria: sec, ...v}))
  .sort((a, b) => b.valor - a.valor);

display(Plot.plot({
  width: 500,
  height: 240,
  marginLeft: 200,
  x: {label: "Valor (R$)", grid: true, tickFormat: d => formatCurrencyCompact(d)},
  y: {label: null},
  marks: [
    Plot.barX(secData, {y: "secretaria", x: "valor", fill: FONTE_COLORS.FIN, tip: true, title: d => `${d.secretaria}\n${d.count} contratos\n${formatCurrencyCompact(d.valor)}`}),
    Plot.ruleX([0]),
  ],
}))
```

  </div>
</div>

```js
const cols = [
  {key: "proposta", label: "Proposta", monospace: true, nowrap: true},
  {key: "municipio", label: "Município", maxWidth: "180px"},
  {key: "uf", label: "UF", width: "50px"},
  {key: "secretaria", label: "Secretaria", maxWidth: "180px"},
  {key: "eixo", label: "Eixo", maxWidth: "160px"},
  {key: "subeixo", label: "Sub-eixo", maxWidth: "160px"},
  {key: "fase_status", label: "Fase", pill: true},
  {key: "valor_financiamento", label: "Financiamento", align: "right", format: v => formatCurrencyCompact(v)},
  {key: "valor_contrapartida", label: "Contrapartida", align: "right", format: v => formatCurrencyCompact(v)},
  {key: "capag", label: "CAPAG", width: "60px"},
  {key: "data_assinatura", label: "Assinatura", format: v => formatDate(v), nowrap: true},
  {key: "previsao_contratacao_2026", label: "Prev. 2026", width: "80px"},
];

display(PortfolioTable(filtered, cols))
```
