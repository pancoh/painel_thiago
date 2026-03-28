export const FONTE_COLORS = {
  FIN: "#e07b39",
  OGU: "#3b7bc8",
  LEGADO: "#7a7a7a",
};

export const REGIAO_COLORS = {
  "Norte": "#78b8b1",
  "Nordeste": "#e5b37a",
  "Centro-Oeste": "#b898d1",
  "Sudeste": "#7ba3d4",
  "Sul": "#82c47e",
};

export const SITUACAO_OBRA_COLORS = {
  "Concluída":        {bg: "rgba(47,107,79,0.10)",  color: "#1d4d3d", border: "rgba(47,107,79,0.18)"},
  "Em execução":      {bg: "rgba(15,118,110,0.10)",  color: "#0b5e57", border: "rgba(15,118,110,0.18)"},
  "Paralisada":       {bg: "rgba(201,151,0,0.12)",   color: "#7a5f00", border: "rgba(201,151,0,0.2)"},
  "Cancelada":        {bg: "rgba(180,35,24,0.08)",   color: "#8e1c13", border: "rgba(180,35,24,0.14)"},
  "A iniciar":        {bg: "rgba(53,108,140,0.10)",  color: "#1d3d5a", border: "rgba(53,108,140,0.18)"},
  "Não iniciada":     {bg: "rgba(53,108,140,0.10)",  color: "#1d3d5a", border: "rgba(53,108,140,0.18)"},
  default:            {bg: "#f0f1ec",                color: "#5b6470", border: "rgba(211,216,223,0.9)"},
};

export function situacaoStyle(text) {
  const key = Object.keys(SITUACAO_OBRA_COLORS).find(k =>
    k !== "default" && String(text ?? "").toLowerCase().includes(k.toLowerCase())
  );
  return SITUACAO_OBRA_COLORS[key] ?? SITUACAO_OBRA_COLORS.default;
}

export const SUSPENSIVA_COLORS = {
  doc_apre: {bg: "#fff3e0", color: "#e65100", label: "Doc. com Pendência"},
  nao_apre: {bg: "#fde2e2", color: "#b71c1c", label: "Doc. Não Apresentado"},
  ambos:    {bg: "#fce4ec", color: "#880e4f", label: "Ambos"},
};

export const UF_REGIAO = {
  AC: "Norte", AM: "Norte", AP: "Norte", PA: "Norte",
  RO: "Norte", RR: "Norte", TO: "Norte",
  AL: "Nordeste", BA: "Nordeste", CE: "Nordeste", MA: "Nordeste",
  PB: "Nordeste", PE: "Nordeste", PI: "Nordeste", RN: "Nordeste",
  SE: "Nordeste",
  DF: "Centro-Oeste", GO: "Centro-Oeste", MS: "Centro-Oeste",
  MT: "Centro-Oeste",
  ES: "Sudeste", MG: "Sudeste", RJ: "Sudeste", SP: "Sudeste",
  PR: "Sul", RS: "Sul", SC: "Sul",
};
