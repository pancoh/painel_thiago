import * as Inputs from "npm:@observablehq/inputs";
import {html} from "npm:htl";

/**
 * Cria um select de filtro com opção "Todos/Todas".
 * @param {string[]} values — valores únicos (sem o "Todos")
 * @param {object} options
 */
export function createSelect(values, {label = "", allLabel = "Todos", value} = {}) {
  const opts = [allLabel, ...values.filter(Boolean).sort()];
  return Inputs.select(opts, {label, value: value && opts.includes(value) ? value : allLabel});
}

/**
 * Cria um input de busca textual.
 */
export function createSearch({label = "Buscar", placeholder = "Município, proposta...", value = ""} = {}) {
  return Inputs.text({label, placeholder, value});
}

/**
 * Aplica filtros genéricos sobre um array de dados.
 * @param {object[]} data
 * @param {object} filters — {campo: valor} onde valor "Todos"/"Todas"/"" é ignorado
 * @param {string} busca — texto de busca livre
 * @param {string[]} buscaFields — campos onde buscar
 */
export function applyFilters(data, filters, busca = "", buscaFields = ["municipio", "uf", "proposta"]) {
  let result = data;

  for (const [key, value] of Object.entries(filters)) {
    if (!value || value === "Todos" || value === "Todas") continue;
    result = result.filter(d => d[key] === value);
  }

  if (busca && busca.trim()) {
    const terms = busca.toLowerCase().split(",").map(t => t.trim()).filter(Boolean);
    result = result.filter(d => {
      const haystack = buscaFields.map(f => String(d[f] ?? "").toLowerCase()).join(" ");
      return terms.some(t => haystack.includes(t));
    });
  }

  return result;
}
