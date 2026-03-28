---
toc: false
---

```js
import {KpiStrip} from "./components/kpi-strip.js";
import {PortfolioTable} from "./components/portfolio-table.js";
import {createSelect, createSearch, applyFilters} from "./components/filter-bar.js";
import {formatCurrencyCompact, formatNumber} from "./lib/formatters.js";
import {SUSPENSIVA_COLORS} from "./lib/constants.js";
```

```js
const ogu = await FileAttachment("data/processed/ogu.json").json();
const suspApre = await FileAttachment("data/processed/suspensiva_apre.json").json();
const suspNaoApre = await FileAttachment("data/processed/suspensiva_nao_apre.json").json();
const summary = await FileAttachment("data/processed/summary.json").json();
```

<div class="dashboard-toolbar">
  <div class="dashboard-toolbar__title">
    <h1>Suspensivas</h1>
    <p>Propostas OGU com pendências documentais</p>
  </div>
</div>

```js
display(KpiStrip([
  {label: "Total com Suspensiva", value: formatNumber(summary.ogu.com_suspensiva), tone: "danger"},
  {label: "Doc. Apresentado c/ Pendência", value: formatNumber(summary.ogu.suspensiva_apre), pills: [{text: "Doc. Apre.", color: "orange"}]},
  {label: "Doc. Não Apresentado", value: formatNumber(summary.ogu.suspensiva_nao_apre), pills: [{text: "Não Apre.", color: "red"}]},
]))
```

```js
// Enriquecer suspensiva com dados do OGU
const oguMap = new Map(ogu.map(d => [d.operacao, d]));
const suspAll = [
  ...suspApre.map(d => ({...d, ...oguMap.get(d.operacao), tipo_label: "Doc. com Pendência"})),
  ...suspNaoApre.map(d => ({...d, ...oguMap.get(d.operacao), tipo_label: "Doc. Não Apresentado"})),
];
```

<div class="grid-two">
  <div class="card">
    <div class="section-heading"><h2>Distribuição por tipo</h2></div>

```js
const tipoData = [
  {tipo: "Doc. com Pendência", count: suspApre.length, valor: d3.sum(suspApre, d => d.valor_repasse || 0)},
  {tipo: "Doc. Não Apresentado", count: suspNaoApre.length, valor: d3.sum(suspNaoApre, d => d.valor_repasse || 0)},
];

display(Plot.plot({
  width: 500,
  height: 200,
  marginLeft: 200,
  x: {label: "Quantidade", grid: true},
  y: {label: null},
  marks: [
    Plot.barX(tipoData, {y: "tipo", x: "count", fill: d => d.tipo === "Doc. com Pendência" ? "#e65100" : "#b71c1c", tip: true}),
    Plot.text(tipoData, {y: "tipo", x: "count", text: d => `${d.count} (${formatCurrencyCompact(d.valor)})`, dx: 4, textAnchor: "start", fontSize: 11}),
    Plot.ruleX([0]),
  ],
}))
```

  </div>
  <div class="card">
    <div class="section-heading"><h2>Suspensivas por UF (top 15)</h2></div>

```js
const ufData = d3.rollups(suspAll, v => v.length, d => d.uf)
  .map(([uf, count]) => ({uf, count}))
  .sort((a, b) => b.count - a.count)
  .slice(0, 15);

display(Plot.plot({
  width: 500,
  height: Math.max(250, ufData.length * 26 + 50),
  marginLeft: 40,
  x: {label: "Quantidade", grid: true},
  y: {label: null, domain: ufData.map(d => d.uf)},
  marks: [
    Plot.barX(ufData, {y: "uf", x: "count", fill: "#c62828", tip: true}),
    Plot.text(ufData, {y: "uf", x: "count", text: d => String(d.count), dx: 4, textAnchor: "start", fontSize: 11}),
    Plot.ruleX([0]),
  ],
}))
```

  </div>
</div>

<div class="card" style="margin-top: 1rem">
  <div class="section-heading"><h2>Checklist de documentos — Doc. Apresentado c/ Pendência</h2><p>Heatmap de pendências por tipo de documento</p></div>

```js
const docFields = [
  {key: "titularidade", label: "Titularidade"},
  {key: "viabilidade_do_terreno", label: "Viabilidade Terreno"},
  {key: "estudos_de_sondagem", label: "Sondagem"},
  {key: "orcamento", label: "Orçamento"},
  {key: "elaboracao_de_projetos", label: "Projetos"},
  {key: "projetos_complementares", label: "Proj. Complementares"},
  {key: "manifestacao_ambiental", label: "Ambiental"},
  {key: "aprovacao_vigilancia_sanitaria", label: "Vig. Sanitária"},
  {key: "aprovacao_bombeiros", label: "Bombeiros"},
  {key: "projeto_de_trabalho_social", label: "Trab. Social"},
];

const heatData = docFields.flatMap(f => {
  const pending = suspApre.filter(d => d[f.key] && d[f.key] !== "Apresentado" && d[f.key] !== "Não se Aplica").length;
  return {doc: f.label, count: pending};
}).sort((a, b) => b.count - a.count);

display(Plot.plot({
  width,
  height: 300,
  marginLeft: 140,
  marginBottom: 40,
  x: {label: "Documentos com pendência", grid: true},
  y: {label: null, domain: heatData.map(d => d.doc)},
  marks: [
    Plot.barX(heatData, {y: "doc", x: "count", fill: "#e65100", tip: true}),
    Plot.text(heatData, {y: "doc", x: "count", text: d => String(d.count), dx: 4, textAnchor: "start", fontSize: 11}),
    Plot.ruleX([0]),
  ],
}))
```

</div>

```js
const ufs = [...new Set(suspAll.map(d => d.uf).filter(Boolean))].sort();
const tipoOptions = ["Todos", "Doc. com Pendência", "Doc. Não Apresentado"];

const ufInput = createSelect(ufs, {label: "UF", allLabel: "Todas"});
const tipoInput = Inputs.select(tipoOptions, {label: "Tipo", value: "Todos"});
const buscaInput = createSearch({placeholder: "Município, operação..."});

const ufVal = Generators.input(ufInput);
const tipoVal = Generators.input(tipoInput);
const buscaVal = Generators.input(buscaInput);
```

<div class="filter-bar">
  ${ufInput}
  ${tipoInput}
  ${buscaInput}
</div>

```js
let suspFiltered = suspAll;
if (ufVal !== "Todas") suspFiltered = suspFiltered.filter(d => d.uf === ufVal);
if (tipoVal !== "Todos") suspFiltered = suspFiltered.filter(d => d.tipo_label === tipoVal);
if (buscaVal?.trim()) {
  const terms = buscaVal.toLowerCase().split(",").map(t => t.trim()).filter(Boolean);
  suspFiltered = suspFiltered.filter(d => {
    const h = [d.municipio, d.uf, d.operacao, d.recebedor].map(v => String(v ?? "").toLowerCase()).join(" ");
    return terms.some(t => h.includes(t));
  });
}

const suspCols = [
  {key: "operacao", label: "Operação", monospace: true, nowrap: true},
  {key: "proposta", label: "Proposta", monospace: true},
  {key: "municipio", label: "Município", maxWidth: "180px"},
  {key: "uf", label: "UF", width: "50px"},
  {key: "programa", label: "Programa", maxWidth: "200px"},
  {key: "tipo_label", label: "Tipo Suspensiva", pill: (val) => {
    if (val === "Doc. com Pendência") return {bg: "#fff3e0", color: "#e65100", border: "transparent"};
    return {bg: "#fde2e2", color: "#b71c1c", border: "transparent"};
  }},
  {key: "situacao_proposta", label: "Sit. Proposta", maxWidth: "160px"},
  {key: "valor_repasse", label: "Repasse", align: "right", format: v => formatCurrencyCompact(v)},
];

display(PortfolioTable(suspFiltered, suspCols))
```
