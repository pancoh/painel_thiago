#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["openpyxl>=3.1"]
# ///
"""ETL: processa NOVO_PAC_Financiamento.xlsx e Relatorios_Analiticos_PBI.xlsx
   e gera JSONs processados em src/data/processed/."""

import json
import re
import unicodedata
from datetime import datetime
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src" / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

UF_REGIAO = {
    "AC": "Norte", "AM": "Norte", "AP": "Norte", "PA": "Norte",
    "RO": "Norte", "RR": "Norte", "TO": "Norte",
    "AL": "Nordeste", "BA": "Nordeste", "CE": "Nordeste", "MA": "Nordeste",
    "PB": "Nordeste", "PE": "Nordeste", "PI": "Nordeste", "RN": "Nordeste",
    "SE": "Nordeste",
    "DF": "Centro-Oeste", "GO": "Centro-Oeste", "MS": "Centro-Oeste",
    "MT": "Centro-Oeste",
    "ES": "Sudeste", "MG": "Sudeste", "RJ": "Sudeste", "SP": "Sudeste",
    "PR": "Sul", "RS": "Sul", "SC": "Sul",
}

UFS_VALIDAS = set(UF_REGIAO.keys())

# Mapeamento de programa OGU -> secretaria (mesmas do FIN)
PROGRAMA_SECRETARIA_RULES = [
    # Mobilidade Urbana
    ("mobilidade", "Secretaria Nacional de Mobilidade Urbana"),
    # Periferias
    ("mcmv", "Secretaria Nacional de Periferias"),
    ("minha casa", "Secretaria Nacional de Periferias"),
    ("periferia viva", "Secretaria Nacional de Periferias"),
    ("urbanização de favelas", "Secretaria Nacional de Periferias"),
    ("urbanizacao de favelas", "Secretaria Nacional de Periferias"),
    ("regularização fundiária", "Secretaria Nacional de Periferias"),
    ("regularizacao fundiaria", "Secretaria Nacional de Periferias"),
    ("contenção de encostas", "Secretaria Nacional de Periferias"),
    ("contencao de encostas", "Secretaria Nacional de Periferias"),
    ("áreas da união", "Secretaria Nacional de Periferias"),
    ("areas da uniao", "Secretaria Nacional de Periferias"),
    ("calamidade", "Secretaria Nacional de Periferias"),
    # Saneamento (default para novo pac água/esgoto/resíduo/drenagem/saneamento)
    ("água", "Secretaria Nacional de Saneamento Ambiental"),
    ("agua", "Secretaria Nacional de Saneamento Ambiental"),
    ("esgotamento", "Secretaria Nacional de Saneamento Ambiental"),
    ("saneamento", "Secretaria Nacional de Saneamento Ambiental"),
    ("resíduo", "Secretaria Nacional de Saneamento Ambiental"),
    ("residuo", "Secretaria Nacional de Saneamento Ambiental"),
    ("drenagem", "Secretaria Nacional de Saneamento Ambiental"),
]


def programa_to_secretaria(programa):
    """Mapeia programa OGU para secretaria."""
    if not programa:
        return None
    p = programa.lower()
    for keyword, secretaria in PROGRAMA_SECRETARIA_RULES:
        if keyword in p:
            return secretaria
    return None


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def slugify(text):
    """Converte header para snake_case limpo."""
    if not text:
        return ""
    s = unicodedata.normalize("NFD", str(text))
    s = re.sub(r"[\u0300-\u036f]", "", s)
    s = re.sub(r"[^a-zA-Z0-9]+", "_", s).strip("_").lower()
    return s


def to_number(value):
    """Converte string numérica BR (1.234,56) ou float para float."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip()
    if not s or s == "-" or s == "—":
        return None
    # Remove R$ e espaços
    s = re.sub(r"[R$\s]", "", s)
    # Formato BR: 1.234.567,89
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def to_iso_date(value):
    """Converte datetime ou string para ISO date string."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d")
    s = str(value).strip()
    if not s or s.lower() in ("nat", "nan", "none", "-", "—", "não", "nao"):
        return None
    # Tenta dd/mm/yyyy
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d/%m/%y"):
        try:
            return datetime.strptime(s[:10], fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def clean_text(value):
    """Limpa texto, retorna None se vazio."""
    if value is None:
        return None
    s = str(value).strip()
    return s if s else None


def split_cidade_uf(value):
    """'FORTALEZA/CE' -> ('FORTALEZA', 'CE')."""
    if not value:
        return None, None
    s = str(value).strip()
    if "/" in s:
        parts = s.rsplit("/", 1)
        return parts[0].strip(), parts[1].strip()
    return s, None


def read_sheet(wb, sheet_name):
    """Lê uma aba do workbook e retorna lista de dicts com headers da 1a linha."""
    ws = wb[sheet_name]
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []
    headers = [str(h).strip() if h else f"col_{i}" for i, h in enumerate(rows[0])]
    data = []
    for row in rows[1:]:
        if all(v is None for v in row):
            continue
        data.append(dict(zip(headers, row)))
    return data


def write_json(filename, data):
    """Escreve JSON compacto."""
    path = OUT / filename
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(f"  -> {path.relative_to(ROOT)} ({len(data) if isinstance(data, list) else 'obj'} registros)")


# ---------------------------------------------------------------------------
# ETL FIN
# ---------------------------------------------------------------------------

def process_fin():
    """Processa NOVO_PAC_Financiamento.xlsx."""
    print("\n[FIN] Processando NOVO_PAC_Financiamento.xlsx...")
    filepath = ROOT / "NOVO_PAC_Financiamento.xlsx"
    wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
    raw = read_sheet(wb, wb.sheetnames[0])
    wb.close()

    # Mapear headers originais -> campo destino
    col_map = {}
    for r in raw[:1]:
        for key in r.keys():
            col_map[key] = key  # guardar original

    result = []
    for row in raw:
        uf_raw = clean_text(row.get("UF"))
        uf = uf_raw if uf_raw in UFS_VALIDAS else None

        val_fin = to_number(row.get("Valor Financiamento (atual)"))
        if val_fin is None:
            val_fin = to_number(row.get("Valor financiamento (Portaria - inicial)"))

        rec = {
            "proposta": clean_text(row.get("Proposta")),
            "ano_portaria": clean_text(row.get("Ano Portaria")),
            "portaria": clean_text(row.get("Portaria")),
            "tipo_proponente": clean_text(row.get("Tipo Proponente")),
            "proponente": clean_text(row.get("Proponente")),
            "uf": uf,
            "regiao": UF_REGIAO.get(uf),
            "municipio": clean_text(row.get("Município Beneficiado")),
            "valor_financiamento": val_fin,
            "valor_financiamento_inicial": to_number(row.get("Valor financiamento (Portaria - inicial)")),
            "valor_contrapartida": to_number(row.get("Valor contrapartida (atual)")),
            "fase_status": clean_text(row.get("Fase Status")),
            "lei": clean_text(row.get("Lei")),
            "garantia": clean_text(row.get("Garantia")),
            "capag": clean_text(row.get("CAPAG")),
            "validacao_proposta": clean_text(row.get("Validação Proposta")),
            "sadipem_stn": clean_text(row.get("Sadipem/STN")),
            "situacao_atualizada": clean_text(row.get("Situação atualizada")),
            "previsao_conclusao_pvl": clean_text(row.get("Previsão Conclusão PVL")),
            "previsao_contratacao_2026": clean_text(row.get("Previsão de Contratação 2026")),
            "secretaria": clean_text(row.get("Secretaria")),
            "eixo": clean_text(row.get("Eixo")),
            "subeixo": clean_text(row.get("Sub-eixo")),
            "modalidade": clean_text(row.get("Modalidade")),
            "data_assinatura": to_iso_date(row.get("Data Assinatura")),
            "contrato_siapf": clean_text(row.get("Contrato SIAPF")),
            "gigov": clean_text(row.get("GIGOV")),
            "data_atualizacao": to_iso_date(row.get("Data atualização")),
            "fonte": "FIN",
        }
        result.append(rec)

    write_json("fin.json", result)
    return result


# ---------------------------------------------------------------------------
# ETL OGU
# ---------------------------------------------------------------------------

def process_ogu():
    """Processa Relatorios_Analiticos_PBI.xlsx — todas as abas."""
    print("\n[OGU] Processando Relatorios_Analiticos_PBI.xlsx...")
    filepath = ROOT / "Relatorios_Analiticos_PBI.xlsx"
    wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)

    print(f"  Abas encontradas: {wb.sheetnames}")

    # --- Analítico Proposta (apenas Ministério das Cidades) ---
    raw_ap_all = read_sheet(wb, "Analítico Proposta")
    raw_ap = [r for r in raw_ap_all if str(r.get("Repassador", "")).strip().upper() == "MINISTERIO DAS CIDADES"]
    print(f"  Analítico Proposta: {len(raw_ap)} linhas (de {len(raw_ap_all)} — filtrado por Ministério das Cidades)")

    ogu = []
    for row in raw_ap:
        mun_raw = clean_text(row.get("Município Beneficiado"))
        municipio, uf_mun = split_cidade_uf(mun_raw)
        uf = uf_mun if uf_mun in UFS_VALIDAS else clean_text(row.get("UF")) if clean_text(row.get("UF")) in UFS_VALIDAS else None

        rec = {
            "proposta": clean_text(row.get("Proposta")),
            "operacao": clean_text(row.get("Operação")),
            "dv": clean_text(row.get("DV")),
            "instrumento": clean_text(row.get("Instrumento")),
            "recebedor": clean_text(row.get("Recebedor")),
            "ente_vinculacao": clean_text(row.get("Ente de vinculação")),
            "uf": uf,
            "regiao": UF_REGIAO.get(uf),
            "municipio": municipio,
            "municipio_uf_raw": mun_raw,
            "unidade_caixa": clean_text(row.get("Unidade CAIXA")),
            "repassador": clean_text(row.get("Repassador")),
            "programa": clean_text(row.get("Programa")),
            "secretaria": programa_to_secretaria(row.get("Programa")),
            "objetivo": clean_text(row.get("Objetivo")),
            "tipo": clean_text(row.get("Tipo")),
            "tipologia": clean_text(row.get("Tipologia")),
            "situacao_tc": clean_text(row.get("Situação do Termo de Compromisso")),
            "situacao_proposta": clean_text(row.get("Situação da Proposta")),
            "valor_repasse": to_number(row.get("Valor Repasse")),
            "valor_investimento": to_number(row.get("Valor Investimento")),
            "valor_empenhado": to_number(row.get("Valor Empenhado")),
            "valor_pago": to_number(row.get("Valor Pago C.Convênio")),
            "acao_orcamentaria": clean_text(row.get("Ação Orçamentária")),
            "envio_caixa": clean_text(row.get("Envio para CAIXA")),
            "suspensiva": clean_text(row.get("Suspensiva")),
            "situacao_obra": clean_text(row.get("situacao_obra_novo_pac")),
            "id_obra": clean_text(row.get("id_obra")),
            "prc_obra_informado": clean_text(row.get("Percentual de obra informado Recebedor")),
            "data_inicio_obra": to_iso_date(row.get("Data Início de Obra (TGov)")),
            "data_ordem_servico": to_iso_date(row.get("Data Previsão / Emissão da Ordem de Serviço")),
            "vi_execucao": to_number(row.get("VI Execução")),
            "data_atualizacao": to_iso_date(row.get("Data Atualização")),
            "fonte": "OGU",
            "has_suspensiva": False,
            "suspensiva_tipo": None,
        }
        ogu.append(rec)

    # --- Suspensiva Doc Apre ---
    raw_sa = read_sheet(wb, "Suspensiva Doc Apre")
    print(f"  Suspensiva Doc Apre: {len(raw_sa)} linhas")

    doc_fields_apre = [
        "Titularidade", "Viabilidade do Terreno", "Estudos de Sondagem",
        "Orçamento", "Elaboração de Projetos", "Projetos Complementares",
        "Manifestação Ambiental", "Aprovação Vigilância Sanitária",
        "Aprovação Bombeiros", "Projeto de Trabalho Social"
    ]

    susp_apre = []
    susp_apre_ops = set()
    for row in raw_sa:
        op = clean_text(row.get("Operação"))
        susp_apre_ops.add(op)
        docs = {}
        for f in doc_fields_apre:
            docs[slugify(f)] = clean_text(row.get(f))
        rec = {
            "operacao": op,
            "proposta": clean_text(row.get("Proposta")),
            "repassador": clean_text(row.get("Repassador")),
            "recebedor": clean_text(row.get("Recebedor")),
            "uf": clean_text(row.get("UF")),
            "municipio_beneficiado": clean_text(row.get("Município Beneficiado")),
            "unidade_caixa": clean_text(row.get("Unidade CAIXA")),
            "programa": clean_text(row.get("Programa")),
            "valor_repasse": to_number(row.get("Valor Repasse")),
            "situacao_analise": clean_text(row.get("Situação da Análise")),
            "tipo_suspensiva": "doc_apre",
            **docs,
        }
        susp_apre.append(rec)

    # --- Suspensiva Doc Não Apre ---
    raw_sna = read_sheet(wb, "Suspensiva Doc Não Apre")
    print(f"  Suspensiva Doc Não Apre: {len(raw_sna)} linhas")

    susp_nao_apre = []
    susp_nao_apre_ops = set()
    for row in raw_sna:
        op = clean_text(row.get("Operação"))
        susp_nao_apre_ops.add(op)
        docs = {}
        for f in doc_fields_apre:
            docs[slugify(f)] = clean_text(row.get(f))
        rec = {
            "operacao": op,
            "proposta": clean_text(row.get("Proposta")),
            "repassador": clean_text(row.get("Repassador")),
            "recebedor": clean_text(row.get("Recebedor")),
            "uf": clean_text(row.get("UF")),
            "municipio_beneficiado": clean_text(row.get("Município Beneficiado")),
            "unidade_caixa": clean_text(row.get("Unidade CAIXA")),
            "programa": clean_text(row.get("Programa")),
            "valor_repasse": to_number(row.get("Valor Repasse")),
            "situacao_analise": clean_text(row.get("Situação da Análise")),
            "tipo_suspensiva": "nao_apre",
            **docs,
        }
        susp_nao_apre.append(rec)

    # --- Join suspensiva flags into OGU ---
    for rec in ogu:
        op = rec["operacao"]
        in_apre = op in susp_apre_ops
        in_nao_apre = op in susp_nao_apre_ops
        if in_apre and in_nao_apre:
            rec["has_suspensiva"] = True
            rec["suspensiva_tipo"] = "ambos"
        elif in_apre:
            rec["has_suspensiva"] = True
            rec["suspensiva_tipo"] = "doc_apre"
        elif in_nao_apre:
            rec["has_suspensiva"] = True
            rec["suspensiva_tipo"] = "nao_apre"

    # --- Legado Migradas ---
    raw_leg = read_sheet(wb, "Legado Migradas")
    print(f"  Legado Migradas: {len(raw_leg)} linhas")

    legado = []
    for row in raw_leg:
        mun_raw = clean_text(row.get("MUNICÍPIO BENEFICIADO"))
        municipio, uf_mun = split_cidade_uf(mun_raw)
        uf = uf_mun if uf_mun in UFS_VALIDAS else clean_text(row.get("UF")) if clean_text(row.get("UF")) in UFS_VALIDAS else None

        prc = to_number(row.get("% FÍSICO REALIZADO"))
        if prc is not None and prc > 1:
            prc = prc  # já em 0-100

        rec = {
            "ativo_inativo": clean_text(row.get("ATIVO_INATIVO")),
            "tipo_operacao": clean_text(row.get("TIPO DE OPERAÇÃO")),
            "proposta": clean_text(row.get("PROPOSTA")),
            "operacao": clean_text(row.get("OPERAÇÃO")),
            "dv": clean_text(row.get("DV")),
            "instrumento": clean_text(row.get("INSTRUMENTO")),
            "repassador": clean_text(row.get("REPASSADOR")),
            "uf": uf,
            "regiao": UF_REGIAO.get(uf),
            "recebedor": clean_text(row.get("RECEBEDOR")),
            "ente_vinculacao": clean_text(row.get("ENTE DE VINCULAÇÃO")),
            "municipio": municipio,
            "municipio_uf_raw": mun_raw,
            "objeto": clean_text(row.get("OBJETO")),
            "modalidade": clean_text(row.get("Modalidade")),
            "modalidade_casa_civil": clean_text(row.get("Modalidade - classificação Casa Civil")),
            "situacao_obra_casa_civil": clean_text(row.get("SITUAÇÃO DA OBRA CASA CIVIL")),
            "prc_fisico_realizado": prc,
            "data_assinatura": to_iso_date(row.get("DATA DA ASSINATURA")),
            "valor_repasse_emprestimo": to_number(row.get("VALOR DE REPASSE/EMPRÉSTIMO")),
            "valor_contrapartida": to_number(row.get("VALOR DE CONTRAPARTIDA ATUAL")),
            "valor_desbloqueado": to_number(row.get("VALOR DESBLOQUEADO/DESEMBOLSADO")),
            "mes_ultimo_desbloqueio": clean_text(row.get("MES ÚLTIMO DESBLOQUEIO/DESEMBOLSO")),
            "situacao_contrato": clean_text(row.get("SITUAÇÃO DO CONTRATO")),
            "situacao_contrato_complemento": clean_text(row.get("Situação Contrato Complemento")),
            "dias_sem_bm": clean_text(row.get("Dias sem Apresentação de BM")),
            "motivo_paralisacao": clean_text(row.get("PRINCIPAL MOTIVO DE PARALISAÇÃO / DETALHAMENTO / DESCRIÇÃO")),
            "principal_entrave": clean_text(row.get("PRINCIPAL ENTRAVE / PLANO DE AÇÃO")),
            "previsao_retomada": clean_text(row.get("PREVISÃO DE RETOMADA")),
            "data_atualizacao": to_iso_date(row.get("dt_atualizacao")),
            "fonte": "LEGADO",
        }
        legado.append(rec)

    wb.close()

    write_json("ogu.json", ogu)
    write_json("legado.json", legado)
    write_json("suspensiva_apre.json", susp_apre)
    write_json("suspensiva_nao_apre.json", susp_nao_apre)

    return ogu, legado, susp_apre, susp_nao_apre


# ---------------------------------------------------------------------------
# Agregações
# ---------------------------------------------------------------------------

def build_aggregations(fin, ogu, legado, susp_apre, susp_nao_apre):
    """Gera arquivos de agregação."""
    print("\n[AGG] Gerando agregações...")

    # --- summary.json ---
    data_etl = None
    for r in fin:
        if r.get("data_atualizacao"):
            data_etl = r["data_atualizacao"]
            break
    if not data_etl:
        for r in ogu:
            if r.get("data_atualizacao"):
                data_etl = r["data_atualizacao"]
                break

    summary = {
        "data_etl": data_etl,
        "fin": {
            "total": len(fin),
            "valor_financiamento_total": sum(r["valor_financiamento"] or 0 for r in fin),
            "valor_contrapartida_total": sum(r["valor_contrapartida"] or 0 for r in fin),
            "com_assinatura": sum(1 for r in fin if r["data_assinatura"]),
        },
        "ogu": {
            "total": len(ogu),
            "valor_repasse_total": sum(r["valor_repasse"] or 0 for r in ogu),
            "valor_investimento_total": sum(r["valor_investimento"] or 0 for r in ogu),
            "valor_empenhado_total": sum(r["valor_empenhado"] or 0 for r in ogu),
            "valor_pago_total": sum(r["valor_pago"] or 0 for r in ogu),
            "com_suspensiva": sum(1 for r in ogu if r["has_suspensiva"]),
            "suspensiva_apre": len(susp_apre),
            "suspensiva_nao_apre": len(susp_nao_apre),
        },
        "legado": {
            "total": len(legado),
            "valor_repasse_total": sum(r["valor_repasse_emprestimo"] or 0 for r in legado),
            "valor_desbloqueado_total": sum(r["valor_desbloqueado"] or 0 for r in legado),
        },
    }
    write_json("summary.json", summary)

    # --- pipeline_fin.json ---
    from collections import Counter
    fase_counts = Counter()
    fase_vals = {}
    for r in fin:
        fase = r["fase_status"] or "Sem status"
        fase_counts[fase] += 1
        fase_vals[fase] = fase_vals.get(fase, 0) + (r["valor_financiamento"] or 0)
    pipeline_fin = [{"fase": k, "count": v, "valor": fase_vals[k]} for k, v in fase_counts.most_common()]
    write_json("pipeline_fin.json", pipeline_fin)

    # --- pipeline_ogu.json ---
    sit_counts = Counter()
    sit_vals = {}
    for r in ogu:
        sit = r["situacao_proposta"] or "Sem status"
        sit_counts[sit] += 1
        sit_vals[sit] = sit_vals.get(sit, 0) + (r["valor_repasse"] or 0)
    pipeline_ogu = [{"fase": k, "count": v, "valor": sit_vals[k]} for k, v in sit_counts.most_common()]
    write_json("pipeline_ogu.json", pipeline_ogu)

    # --- geo_uf.json ---
    ufs = {}
    for r in fin:
        uf = r["uf"]
        if not uf:
            continue
        if uf not in ufs:
            ufs[uf] = {"uf": uf, "regiao": r["regiao"], "n_fin": 0, "vlr_fin": 0, "n_ogu": 0, "vlr_ogu": 0, "n_legado": 0, "vlr_legado": 0}
        ufs[uf]["n_fin"] += 1
        ufs[uf]["vlr_fin"] += r["valor_financiamento"] or 0
    for r in ogu:
        uf = r["uf"]
        if not uf:
            continue
        if uf not in ufs:
            ufs[uf] = {"uf": uf, "regiao": r["regiao"], "n_fin": 0, "vlr_fin": 0, "n_ogu": 0, "vlr_ogu": 0, "n_legado": 0, "vlr_legado": 0}
        ufs[uf]["n_ogu"] += 1
        ufs[uf]["vlr_ogu"] += r["valor_repasse"] or 0
    for r in legado:
        uf = r["uf"]
        if not uf:
            continue
        if uf not in ufs:
            ufs[uf] = {"uf": uf, "regiao": r["regiao"], "n_fin": 0, "vlr_fin": 0, "n_ogu": 0, "vlr_ogu": 0, "n_legado": 0, "vlr_legado": 0}
        ufs[uf]["n_legado"] += 1
        ufs[uf]["vlr_legado"] += r["valor_repasse_emprestimo"] or 0

    geo_uf = sorted(ufs.values(), key=lambda x: x["n_fin"] + x["n_ogu"] + x["n_legado"], reverse=True)
    write_json("geo_uf.json", geo_uf)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("ETL Painel Novo PAC")
    print("=" * 60)

    fin = process_fin()
    ogu, legado, susp_apre, susp_nao_apre = process_ogu()
    build_aggregations(fin, ogu, legado, susp_apre, susp_nao_apre)

    print("\n" + "=" * 60)
    print("ETL concluído com sucesso!")
    print("=" * 60)
