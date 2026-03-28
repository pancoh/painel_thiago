const currencyFormatter = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

const currencyCompactFormatter = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
  notation: "compact",
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
});

const numberFormatter = new Intl.NumberFormat("pt-BR");

const percentFormatter = new Intl.NumberFormat("pt-BR", {
  style: "percent",
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
});

export function formatCurrency(value) {
  if (value == null || value === "") return "—";
  return currencyFormatter.format(Number(value) || 0);
}

export function formatCurrencyCompact(value) {
  if (value == null || value === "") return "—";
  return currencyCompactFormatter.format(Number(value) || 0);
}

export function formatNumber(value) {
  if (value == null || value === "") return "—";
  return numberFormatter.format(Number(value) || 0);
}

export function formatPercent(value) {
  if (value == null || value === "") return "—";
  const num = Number(value);
  const v = num > 1 ? num / 100 : num;
  return percentFormatter.format(v);
}

export function formatDate(value) {
  if (!value) return "—";
  const d = new Date(`${String(value).substring(0, 10)}T12:00:00Z`);
  if (isNaN(d)) return String(value);
  return new Intl.DateTimeFormat("pt-BR", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
  }).format(d);
}
