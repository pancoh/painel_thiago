import * as Plot from "npm:@observablehq/plot";
import {formatCurrencyCompact} from "../lib/formatters.js";

/**
 * Gráfico de barras horizontais para pipeline/funil.
 * @param {Array<{fase, count, valor}>} data
 * @param {object} options
 */
export function PipelineChart(data, {
  width = 640,
  height,
  valueField = "count",
  labelField = "fase",
  colorField,
  color = "#0f766e",
  title = "",
  showValue = true,
  marginLeft = 260,
} = {}) {
  const h = height ?? Math.max(300, data.length * 36 + 60);

  return Plot.plot({
    width,
    height: h,
    marginLeft,
    marginRight: 60,
    x: {label: valueField === "valor" ? "Valor (R$)" : "Quantidade", grid: true},
    y: {label: null, domain: data.map(d => d[labelField])},
    color: colorField ? {legend: true} : undefined,
    marks: [
      Plot.barX(data, {
        y: labelField,
        x: valueField,
        fill: colorField ?? color,
        tip: true,
        title: d => `${d[labelField]}\n${d.count} contratos\n${formatCurrencyCompact(d.valor)}`,
      }),
      showValue ? Plot.text(data, {
        y: labelField,
        x: valueField,
        text: d => valueField === "valor" ? formatCurrencyCompact(d[valueField]) : String(d[valueField]),
        dx: 4,
        textAnchor: "start",
        fontSize: 11,
        fill: "currentColor",
      }) : null,
      Plot.ruleX([0]),
    ].filter(Boolean),
  });
}
