---
toc: false
---

```js
import {KpiStrip} from "./components/kpi-strip.js";
import {PipelineChart} from "./components/pipeline-chart.js";
import {PortfolioTable} from "./components/portfolio-table.js";
import {createSelect, createSearch, applyFilters} from "./components/filter-bar.js";
import {formatCurrency, formatCurrencyCompact, formatNumber, formatDate} from "./lib/formatters.js";
import {FONTE_COLORS, SUSPENSIVA_COLORS} from "./lib/constants.js";
```

```js
const ogu = await FileAttachment("data/processed/ogu.json").json();
const pipelineOgu = await FileAttachment("data/processed/pipeline_ogu.json").json();
const summary = await FileAttachment("data/processed/summary.json").json();
```

<div class="dashboard-toolbar">
  <div class="dashboard-toolbar__title">
    <h1>OGU — Repasses</h1>
    <p>Propostas de transferência voluntária (Orçamento Geral da União)</p>
  </div>
  <div class="dashboard-toolbar__meta">
    Atualizado em ${summary.data_etl ? new Date(summary.data_etl + "T12:00:00Z").toLocaleDateString("pt-BR") : "—"}
  </div>
</div>

```js
display(KpiStrip([
  {label: "Total de Propostas", value: formatNumber(summary.ogu.total), tone: "ogu"},
  {label: "Valor Repasse", value: formatCurrencyCompact(summary.ogu.valor_repasse_total)},
  {label: "Valor Empenhado", value: formatCurrencyCompact(summary.ogu.valor_empenhado_total), detail: `${((summary.ogu.valor_empenhado_total / summary.ogu.valor_repasse_total) * 100).toFixed(1)}%`},
  {label: "Valor Pago", value: formatCurrencyCompact(summary.ogu.valor_pago_total), detail: `${((summary.ogu.valor_pago_total / summary.ogu.valor_repasse_total) * 100).toFixed(1)}%`},
  {label: "Com Suspensiva", value: formatNumber(summary.ogu.com_suspensiva), tone: "danger", pills: [
    {text: `Doc. Apre. ${summary.ogu.suspensiva_apre}`, color: "orange"},
    {text: `Não Apre. ${summary.ogu.suspensiva_nao_apre}`, color: "red"},
  ]},
]))
```

```js
const ufs = [...new Set(ogu.map(d => d.uf).filter(Boolean))].sort();
const secretarias = [...new Set(ogu.map(d => d.secretaria).filter(Boolean))].sort();
const programas = [...new Set(ogu.map(d => d.programa).filter(Boolean))].sort();
const situacoes = [...new Set(ogu.map(d => d.situacao_proposta).filter(Boolean))].sort();
const tipologias = [...new Set(ogu.map(d => d.tipologia).filter(Boolean))].sort();
const suspOptions = ["Todas", "Com suspensiva", "Sem suspensiva"];

const secretariaInput = createSelect(secretarias, {label: "Secretaria", allLabel: "Todas"});
const ufInput = createSelect(ufs, {label: "UF", allLabel: "Todas"});
const programaInput = createSelect(programas, {label: "Programa", allLabel: "Todos"});
const situacaoInput = createSelect(situacoes, {label: "Situação", allLabel: "Todas"});
const tipologiaInput = createSelect(tipologias, {label: "Tipologia", allLabel: "Todas"});
const suspInput = Inputs.select(suspOptions, {label: "Suspensiva", value: "Todas"});
const buscaInput = createSearch({label: "Buscar", placeholder: "Município, proposta..."});

const secretaria = Generators.input(secretariaInput);
const uf = Generators.input(ufInput);
const programa = Generators.input(programaInput);
const situacao = Generators.input(situacaoInput);
const tipologia = Generators.input(tipologiaInput);
const susp = Generators.input(suspInput);
const busca = Generators.input(buscaInput);
```

<div class="filter-bar">
  ${secretariaInput}
  ${ufInput}
  ${programaInput}
  ${situacaoInput}
  ${tipologiaInput}
  ${suspInput}
  ${buscaInput}
</div>

```js
let filtered = applyFilters(ogu, {secretaria, uf, programa, situacao_proposta: situacao, tipologia}, busca, ["municipio", "uf", "proposta", "recebedor", "operacao"]);
if (susp === "Com suspensiva") filtered = filtered.filter(d => d.has_suspensiva);
if (susp === "Sem suspensiva") filtered = filtered.filter(d => !d.has_suspensiva);
```

<div class="card" style="margin-bottom: 1rem">
  <div class="section-heading"><h2>Pipeline — Situação da Proposta</h2></div>

```js
const pipeData = d3.rollups(filtered, v => ({count: v.length, valor: d3.sum(v, d => d.valor_repasse || 0)}), d => d.situacao_proposta || "Sem status")
  .map(([fase, v]) => ({fase, ...v}))
  .sort((a, b) => b.count - a.count);

display(PipelineChart(pipeData, {width: width, color: FONTE_COLORS.OGU, marginLeft: 280}))
```

</div>

<div class="grid-three" style="grid-template-columns: 1fr 1fr 1fr">
  <div class="card">
    <div class="section-heading"><h2>Repasse</h2></div>
    <strong style="font-size:1.5rem">${formatCurrencyCompact(d3.sum(filtered, d => d.valor_repasse || 0))}</strong>
  </div>
  <div class="card">
    <div class="section-heading"><h2>Empenhado</h2></div>
    <strong style="font-size:1.5rem">${formatCurrencyCompact(d3.sum(filtered, d => d.valor_empenhado || 0))}</strong>
  </div>
  <div class="card">
    <div class="section-heading"><h2>Pago</h2></div>
    <strong style="font-size:1.5rem">${formatCurrencyCompact(d3.sum(filtered, d => d.valor_pago || 0))}</strong>
  </div>
</div>

```js
function suspPill(val, row) {
  if (!row.has_suspensiva) return {bg: "transparent", color: "inherit", border: "transparent"};
  const s = SUSPENSIVA_COLORS[row.suspensiva_tipo] ?? SUSPENSIVA_COLORS.doc_apre;
  return {bg: s.bg, color: s.color, border: "transparent"};
}

const cols = [
  {key: "proposta", label: "Proposta", monospace: true, nowrap: true},
  {key: "municipio", label: "Município", maxWidth: "180px"},
  {key: "uf", label: "UF", width: "50px"},
  {key: "secretaria", label: "Secretaria", maxWidth: "200px"},
  {key: "programa", label: "Programa", maxWidth: "200px"},
  {key: "tipologia", label: "Tipologia", maxWidth: "160px"},
  {key: "situacao_proposta", label: "Situação", pill: true},
  {key: "situacao_obra", label: "Sit. Obra", maxWidth: "140px"},
  {key: "valor_repasse", label: "Repasse", align: "right", format: v => formatCurrencyCompact(v)},
  {key: "valor_empenhado", label: "Empenhado", align: "right", format: v => formatCurrencyCompact(v)},
  {key: "valor_pago", label: "Pago", align: "right", format: v => formatCurrencyCompact(v)},
  {key: "suspensiva_tipo", label: "Suspensiva", pill: suspPill, format: (v, r) => r.has_suspensiva ? (SUSPENSIVA_COLORS[v]?.label ?? v) : "—"},
];

display(PortfolioTable(filtered, cols))
```
