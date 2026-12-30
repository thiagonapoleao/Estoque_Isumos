import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import io
import json
import math
import re
import unicodedata
import zipfile
import xml.etree.ElementTree as ET
import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry
import streamlit.components.v1 as components
import altair as alt
import os
import base64

# --- 1. CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(
    page_title="Gestão de Conferência de Mercadorias",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Função utilitária para codificação de imagem em Base64
def carregar_imagem_base64(caminho_imagem: str) -> str:
    if os.path.exists(caminho_imagem):
        with open(caminho_imagem, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    return ""

# --- DESIGN SYSTEM CORPORATIVO: COMPACTAÇÃO PRECISA E EQUILIBRADA ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"], [class*="st-"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
        font-size: 12.5px !important;
        color: #1e293b;
    }

    /* Container Centralizado com Menos Folga Superior */
    .block-container {
        max-width: 1240px !important;
        margin-left: auto !important;
        margin-right: auto !important;
        padding-top: 0.6rem !important;
        padding-bottom: 1.8rem !important;
        padding-left: 1.2rem !important;
        padding-right: 1.2rem !important;
    }

    /* Top Bar Container Slim */
    div[data-testid="stVerticalBlockBorderWrapper"]:has(.topbar-wrapper-marker) {
        background: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 8px !important;
        padding: 3px 8px !important;
        margin-bottom: 14px !important;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04) !important;
    }

    /* Bloco da Logo e Título com Encaixe Preciso */
    .brand-box {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 0;
    }
    .brand-logo-img {
        height: 28px;
        max-width: 85px;
        object-fit: contain;
        display: block;
    }
    .brand-logo-icon {
        width: 28px;
        height: 28px;
        min-width: 28px;
        background: linear-gradient(135deg, #1d4ed8 0%, #1e40af 100%);
        color: #ffffff;
        border-radius: 6px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 14px;
        box-shadow: 0 2px 6px rgba(29, 78, 216, 0.25);
    }
    .brand-text-col {
        display: flex;
        flex-direction: column;
        justify-content: center;
        line-height: 1.1;
    }
    .brand-title {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 12px !important;
        font-weight: 800 !important;
        color: #0f172a !important;
        letter-spacing: -0.2px;
        white-space: nowrap;
    }
    .brand-subtitle {
        font-size: 8px !important;
        font-weight: 700 !important;
        color: #64748b !important;
        letter-spacing: 0.5px;
        text-transform: uppercase;
    }

    /* BOTÕES DA TOPBAR: Altura Reduzida e Tipografia Compacta Sem Corte */
    .nav-btn-active button,
    .nav-btn-inactive button,
    .nav-btn-sync button {
        height: 28px !important;
        min-height: 28px !important;
        max-height: 28px !important;
        padding: 0 6px !important;
        font-size: 10px !important;
        font-weight: 600 !important;
        border-radius: 5px !important;
        letter-spacing: -0.15px !important;
        white-space: nowrap !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        transition: all 0.15s ease !important;
    }
    .nav-btn-active button *,
    .nav-btn-inactive button *,
    .nav-btn-sync button * {
        font-size: 10px !important;
        line-height: 1 !important;
        white-space: nowrap !important;
    }

    /* BOTÃO ATIVO: Destaque Azul Primário com Foco Nítido */
    .nav-btn-active button {
        background: linear-gradient(135deg, #1d4ed8 0%, #2563eb 100%) !important;
        border: 1px solid #1d4ed8 !important;
        box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.28), 0 2px 5px rgba(29, 78, 216, 0.3) !important;
        transform: scale(1.01) !important;
    }
    .nav-btn-active button,
    .nav-btn-active button *,
    .nav-btn-active button p,
    .nav-btn-active button span {
        color: #ffffff !important;
        fill: #ffffff !important;
        font-weight: 700 !important;
    }

    /* BOTÃO INATIVO: Superfície Clara Neutra */
    .nav-btn-inactive button {
        background-color: #f8fafc !important;
        background-image: none !important;
        border: 1px solid #cbd5e1 !important;
        box-shadow: none !important;
    }
    .nav-btn-inactive button,
    .nav-btn-inactive button *,
    .nav-btn-inactive button p,
    .nav-btn-inactive button span {
        color: #334155 !important;
        fill: #334155 !important;
        font-weight: 600 !important;
    }
    .nav-btn-inactive button:hover {
        background-color: #eff6ff !important;
        border-color: #93c5fd !important;
    }
    .nav-btn-inactive button:hover,
    .nav-btn-inactive button:hover * {
        color: #1d4ed8 !important;
    }

    /* BOTÃO SINCRONIZAR */
    .nav-btn-sync button {
        background-color: #ffffff !important;
        background-image: none !important;
        border: 1px solid #cbd5e1 !important;
    }
    .nav-btn-sync button,
    .nav-btn-sync button *,
    .nav-btn-sync button p,
    .nav-btn-sync button span {
        color: #1d4ed8 !important;
        font-size: 11px !important;
        font-weight: 700 !important;
    }
    .nav-btn-sync button:hover {
        background-color: #eff6ff !important;
        border-color: #2563eb !important;
    }

    /* BOTÕES DE AÇÃO DO CORPO */
    div.stButton:not(.nav-btn-active):not(.nav-btn-inactive):not(.nav-btn-sync):not(.danger-btn) > button {
        background: linear-gradient(135deg, #1d4ed8 0%, #2563eb 100%) !important;
        border: 1px solid #1d4ed8 !important;
        border-radius: 6px !important;
        font-weight: 600 !important;
        padding: 6px 16px !important;
        font-size: 11.5px !important;
        letter-spacing: 0.1px !important;
        box-shadow: 0 3px 8px rgba(29, 78, 216, 0.22) !important;
        transition: all 0.15s ease !important;
    }
    div.stButton:not(.nav-btn-active):not(.nav-btn-inactive):not(.nav-btn-sync):not(.danger-btn) > button,
    div.stButton:not(.nav-btn-active):not(.nav-btn-inactive):not(.nav-btn-sync):not(.danger-btn) > button * {
        color: #ffffff !important;
        font-weight: 600 !important;
    }
    div.stButton:not(.nav-btn-active):not(.nav-btn-inactive):not(.nav-btn-sync):not(.danger-btn) > button:hover {
        background: linear-gradient(135deg, #1e40af 0%, #1d4ed8 100%) !important;
        box-shadow: 0 0 0 2.5px rgba(37, 99, 235, 0.3), 0 5px 12px rgba(29, 78, 216, 0.3) !important;
    }

    /* BOTÃO DE AÇÃO PERIGOSA (EXCLUSÃO / VERMELHO) */
    .danger-btn button {
        background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%) !important;
        border: 1px solid #b91c1c !important;
        border-radius: 6px !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        font-size: 11.5px !important;
        box-shadow: 0 3px 8px rgba(220, 38, 38, 0.25) !important;
        transition: all 0.15s ease !important;
    }
    .danger-btn button:hover {
        background: linear-gradient(135deg, #b91c1c 0%, #991b1b 100%) !important;
        box-shadow: 0 0 0 2.5px rgba(239, 68, 68, 0.35), 0 5px 12px rgba(185, 28, 28, 0.35) !important;
    }
    .danger-btn button * {
        color: #ffffff !important;
        font-weight: 700 !important;
    }

    /* Tipografia de Cabeçalho da Página */
    .main-title {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 16.5px !important;
        font-weight: 700 !important;
        color: #0f172a !important;
        margin-bottom: 2px !important;
        padding-bottom: 4px !important;
        border-bottom: 1.5px solid #e2e8f0 !important;
        letter-spacing: -0.2px !important;
    }
    .sub-title {
        font-size: 11px !important;
        color: #64748b !important;
        margin-bottom: 12px !important;
    }

    /* Grid de Métricas / KPIs Compactas */
    .metric-container {
        display: flex;
        gap: 10px;
        margin-bottom: 16px;
        flex-wrap: wrap;
    }
    .metric-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 6px;
        padding: 8px 12px;
        flex: 1;
        min-width: 150px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
    }
    .metric-card span {
        font-size: 9.5px !important;
        color: #64748b;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.4px;
        display: block;
    }
    .metric-card strong {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 14.5px !important;
        color: #0f172a;
        margin-top: 2px;
        font-weight: 700;
        display: block;
    }

    /* Rótulo fora do input (padrão de formulário) + Caixa compacta */
    .field-label-outside {
        font-size: 11px !important;
        font-weight: 600 !important;
        color: #0f172a !important;
        margin-bottom: 4px !important;
        line-height: 1.2 !important;
    }
    .metric-card-compact {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 5px;
        padding: 7px 10px;
        margin-bottom: 10px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
        min-height: 33px;
        display: flex;
        align-items: center;
    }
    .metric-card-compact strong {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
        font-size: 11px !important;
        color: #0f172a;
        font-weight: 600;
        display: block;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        width: 100%;
    }

    /* Dica de Teclado */
    .keyboard-hint {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        padding: 4px 8px;
        border-radius: 5px;
        font-size: 10.5px !important;
        color: #334155;
        display: inline-flex;
        align-items: center;
        gap: 5px;
        margin-bottom: 8px;
    }
    .keyboard-hint kbd {
        background: #f1f5f9;
        border: 1px solid #cbd5e1;
        border-bottom-width: 2px;
        padding: 1px 4px;
        border-radius: 3px;
        font-weight: 700;
        font-size: 9.5px !important;
        color: #0f172a;
    }

    /* Box de Divergência */
    .divergence-box {
        background-color: #fffbeb;
        border: 1px solid #fde68a;
        border-radius: 6px;
        padding: 9px 12px;
        margin-top: 8px;
        margin-bottom: 10px;
        font-size: 11px !important;
    }

    /* Box de Alerta Vermelho / Exclusão */
    .danger-box {
        background-color: #fef2f2;
        border: 1px solid #fecaca;
        border-radius: 6px;
        padding: 10px 14px;
        margin-top: 8px;
        margin-bottom: 12px;
        font-size: 11px !important;
    }

    /* Formulários e Inputs Compactos */
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    input, textarea, select {
        font-size: 11.5px !important;
        border-radius: 5px !important;
    }
    label p {
        font-size: 11px !important;
        font-weight: 600 !important;
        color: #0f172a !important;
    }

    [data-testid="stDataFrame"] div, [data-testid="stDataEditor"] div {
        font-size: 11px !important;
    }

    /* Formatação de Impressão */
    @media print {
        header, .stSidebar, .stButton, [data-testid="stToolbar"], footer, .no-print, [data-testid="stVerticalBlockBorderWrapper"]:has(.topbar-wrapper-marker) {
            display: none !important;
        }
        .block-container {
            max-width: 100% !important;
            padding: 0 !important;
        }
        .printable-area {
            display: block !important;
            width: 100% !important;
            margin: 0 !important;
            padding: 0 !important;
        }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        th, td {
            border: 1px solid #1e293b !important;
            padding: 3px 5px !important;
            font-size: 9.5px !important;
        }
    }
</style>
""", unsafe_allow_html=True)

# --- 2. CONFIGURAÇÃO DA API, LINKS DA PLANILHA & SESSÃO RESILIENTE ---
API_URL = "https://script.google.com/macros/s/AKfycbx6Dvaz55Vd9gzOmG5HHhvdrkRSF9w1kx4Ie7mxrWcQnjjOj1rf0ND7JIGEb1Jk-yCi/exec"
SPREADSHEET_ID = "1DyXafh0_uAh0oOKuhQzqBJA8jRG1gX2YvL2a_rOz8Y0"
GID_CONFERENCIA = "0"
GID_ESTOQUE = "593487989"
GID_CONTAGEM_CICLICA = "326034891"
ABA_CONTAGEM_CICLICA = "Contagem Ciclica"

GRUPOS_ESTOQUE_PERMITIDOS = {
    "1 INSUMOS",
    "3 SNACKS",
    "6 DESCARTAVEIS",
}

URL_CONFERENCIA_CSV = f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/export?format=csv&gid={GID_CONFERENCIA}"
URL_ESTOQUE_CSV = f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/export?format=csv&gid={GID_ESTOQUE}"
URL_CONTAGEM_CICLICA_CSV = f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/export?format=csv&gid={GID_CONTAGEM_CICLICA}"

def get_session():
    session = requests.Session()
    retries = Retry(
        total=3,
        backoff_factor=1.5,
        status_forcelist=[500, 502, 503, 504],
        raise_on_status=False
    )
    adapter = HTTPAdapter(max_retries=retries)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session

def _normalizar_texto_grupo(val) -> str:
    s = "" if val is None else str(val).replace("\xa0", " ").strip()
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"\s+", " ", s).upper().strip()
    return s

def _chave_produto(val) -> str:
    s = "" if val is None else str(val).replace("\xa0", "").strip()
    s = re.sub(r"\.0$", "", s)
    return s.upper()

# --- 3. COMUNICAÇÃO HTTP COM GOOGLE APPS SCRIPT & LEITURA DE ABAS ---
def enviar_dados_apps_script(payload: dict) -> dict:
    try:
        session = get_session()
        payload_str = json.dumps(payload, default=str)
        headers = {"Content-Type": "text/plain;charset=utf-8"}
        
        response = session.post(
            API_URL,
            data=payload_str,
            headers=headers,
            allow_redirects=True,
            timeout=60
        )
        
        if response.status_code != 200:
            return {"status": "error", "message": f"HTTP {response.status_code}: {response.text[:200]}"}
        
        try:
            return response.json()
        except Exception:
            return {"status": "error", "message": f"Resposta inválida da API: {response.text[:250]}"}
    except Exception as ex:
        return {"status": "error", "message": f"Falha de conexão: {str(ex)}"}

def normalizar_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df

    if "remessa" in df.columns:
        df["remessa"] = df["remessa"].fillna("").astype(str)
        df["remessa"] = df["remessa"].str.replace(r"\.0$", "", regex=True).str.strip()

    for col in ["produto", "descricao", "local", "conferente", "observacao"]:
        if col in df.columns:
            df[col] = df[col].fillna("").astype(str).str.strip()

    return df

@st.cache_data(ttl=180, show_spinner=False)
def carregar_dados_planilha_cached():
    try:
        session = get_session()
        r = session.get(f"{API_URL}?action=listar", allow_redirects=True, timeout=60)
        if r.status_code == 200:
            try:
                dados = r.json()
                if isinstance(dados, list):
                    df = pd.DataFrame(dados)
                    return normalizar_dataframe(df)
            except Exception:
                pass
        return pd.DataFrame()
    except Exception:
        return pd.DataFrame()

def carregar_dados_planilha():
    try:
        return carregar_dados_planilha_cached()
    except Exception as e:
        st.error(f"Erro ao buscar registros da planilha: {e}")
        return pd.DataFrame()

def _normalizar_numero_br(serie: pd.Series) -> pd.Series:
    def _conv(val):
        if pd.isna(val):
            return 0.0
        s = str(val).replace("\xa0", "").replace(" ", "").strip()
        if s == "" or s.lower() in ["nan", "none", "-"]:
            return 0.0
        s = re.sub(r"[^0-9,.\-]", "", s)
        if s == "" or s in ["-", ",", "."]:
            return 0.0
        if "," in s and "." in s:
            s = s.replace(".", "").replace(",", ".")
        elif "," in s:
            s = s.replace(",", ".")
        try:
            return float(s)
        except Exception:
            return 0.0
    return serie.apply(_conv)

@st.cache_data(ttl=180, show_spinner=False)
def carregar_estoque_cached():
    df_raw = pd.DataFrame()

    try:
        df_raw = pd.read_csv(URL_ESTOQUE_CSV, dtype=str, keep_default_na=False)
    except Exception:
        df_raw = pd.DataFrame()

    if df_raw.empty:
        try:
            session = get_session()
            r = session.get(f"{API_URL}?action=listar_estoque", allow_redirects=True, timeout=25)
            if r.status_code == 200:
                dados = r.json()
                if isinstance(dados, list) and len(dados) > 0:
                    df_raw = pd.DataFrame(dados)
        except Exception:
            return pd.DataFrame()

    if df_raw.empty:
        return pd.DataFrame()

    if df_raw.shape[1] >= 5:
        saida_proc = df_raw.iloc[:, 5] if df_raw.shape[1] > 5 else 0.0
        estoque_real = df_raw.iloc[:, 7] if df_raw.shape[1] > 7 else 0.0
        df_est = pd.DataFrame({
            "produto": df_raw.iloc[:, 0],
            "descricao": df_raw.iloc[:, 1],
            "grupo": df_raw.iloc[:, 2],
            "estoque_fisico": df_raw.iloc[:, 4],
            "saida_em_processo": saida_proc,
            "estoque_real": estoque_real,
        })
    else:
        cols_lower = {str(c).strip().lower(): c for c in df_raw.columns}
        col_prod = next((v for k, v in cols_lower.items() if any(t in k for t in ["produto", "código", "codigo", "sku"])), df_raw.columns[0])
        col_desc = next((v for k, v in cols_lower.items() if any(t in k for t in ["descri", "nome"])), df_raw.columns[1] if df_raw.shape[1] > 1 else None)
        col_grupo = next((v for k, v in cols_lower.items() if any(t in k for t in ["grupo", "categoria"])), df_raw.columns[2] if df_raw.shape[1] > 2 else None)
        col_est = next((v for k, v in cols_lower.items() if any(t in k for t in ["estoque", "saldo", "fisico", "físico", "qtd", "quant"])), df_raw.columns[-1])
        col_saida = next((v for k, v in cols_lower.items() if "processo" in k or "saída" in k or "saida" in k), None)
        col_real = next((v for k, v in cols_lower.items() if "real" in k), None)
        df_est = pd.DataFrame({
            "produto": df_raw[col_prod],
            "descricao": df_raw[col_desc] if col_desc else "",
            "grupo": df_raw[col_grupo] if col_grupo else "GERAL",
            "estoque_fisico": df_raw[col_est],
            "saida_em_processo": df_raw[col_saida] if col_saida else 0.0,
            "estoque_real": df_raw[col_real] if col_real else 0.0,
        })

    df_est["produto"] = df_est["produto"].fillna("").astype(str).str.replace(r"\.0$", "", regex=True).str.strip()
    df_est["descricao"] = df_est["descricao"].fillna("").astype(str).str.strip()
    df_est["grupo"] = df_est["grupo"].fillna("GERAL").astype(str).str.strip()
    df_est.loc[df_est["grupo"] == "", "grupo"] = "GERAL"
    df_est["estoque_fisico"] = _normalizar_numero_br(df_est["estoque_fisico"])
    df_est["saida_em_processo"] = _normalizar_numero_br(df_est["saida_em_processo"])
    df_est["estoque_real"] = _normalizar_numero_br(df_est["estoque_real"])

    df_est = df_est[
        ~df_est["produto"].str.lower().isin(["", "nan", "none", "total", "subtotal", "produto", "codigo", "código"])
    ].copy()

    if df_est.empty:
        return df_est

    df_est = (
        df_est.groupby("produto", as_index=False)
        .agg(
            descricao=("descricao", lambda s: next((x for x in reversed(s.tolist()) if str(x).strip()), "")),
            grupo=("grupo", lambda s: next((x for x in reversed(s.tolist()) if str(x).strip()), "GERAL")),
            estoque_fisico=("estoque_fisico", "sum"),
            saida_em_processo=("saida_em_processo", "sum"),
            estoque_real=("estoque_real", "sum"),
        )
    )
    return df_est.reset_index(drop=True)

@st.cache_data(ttl=120, show_spinner=False)
def carregar_contagem_ciclica_cached():
    try:
        df_cc = pd.read_csv(URL_CONTAGEM_CICLICA_CSV, dtype=str, keep_default_na=False)
        if df_cc.empty:
            return pd.DataFrame()
        mask_nao_vazia = df_cc.apply(lambda r: any(str(v).strip() != "" for v in r), axis=1)
        df_cc = df_cc[mask_nao_vazia].reset_index(drop=True)
        return df_cc
    except Exception:
        return pd.DataFrame()

def extrair_codigos_contados_no_ciclo(df_hist_cc: pd.DataFrame, data_inicio: datetime) -> set:
    if df_hist_cc is None or df_hist_cc.empty:
        return set()

    cols_lower = {str(c).strip().lower(): c for c in df_hist_cc.columns}
    col_prod = next((v for k, v in cols_lower.items() if any(t in k for t in ["produto", "código", "codigo", "sku"])), None)
    col_data = next((v for k, v in cols_lower.items() if "data" in k), None)

    if col_prod is None and df_hist_cc.shape[1] >= 3:
        col_prod = df_hist_cc.columns[2]
    if col_data is None and df_hist_cc.shape[1] >= 1:
        col_data = df_hist_cc.columns[0]

    if col_prod is None:
        return set()

    df_tmp = df_hist_cc.copy()
    df_tmp["_prod_limpo"] = df_tmp[col_prod].apply(_chave_produto)

    if col_data is not None:
        dt_s = pd.to_datetime(df_tmp[col_data], format="%d/%m/%Y", errors="coerce").fillna(
            pd.to_datetime(df_tmp[col_data], errors="coerce", dayfirst=True)
        )
        df_tmp = df_tmp[dt_s.isna() | (dt_s >= pd.Timestamp(data_inicio.date()))]

    return set(df_tmp["_prod_limpo"][df_tmp["_prod_limpo"] != ""].unique().tolist())

@st.cache_data(ttl=300, show_spinner=False)
def carregar_lista_conferentes():
    try:
        session = get_session()
        r = session.get(f"{API_URL}?action=get_conferentes", allow_redirects=True, timeout=40)
        if r.status_code == 200:
            try:
                lista = r.json()
                if isinstance(lista, list) and len(lista) > 0:
                    return sorted([str(x).strip() for x in lista if str(x).strip()])
            except Exception:
                return []
        return []
    except Exception:
        return []

def enviar_cadastro_conferente(nome):
    payload = {"action": "cadastrar_conferente", "nome": nome}
    res = enviar_dados_apps_script(payload)
    carregar_lista_conferentes.clear()
    return res

def enviar_importacao_planilha(linhas):
    payload = {"action": "importar", "linhas": linhas}
    res = enviar_dados_apps_script(payload)
    carregar_dados_planilha_cached.clear()
    return res

def enviar_atualizacao_conferencia(itens):
    payload = {"action": "atualizar", "itens": itens}
    res = enviar_dados_apps_script(payload)
    carregar_dados_planilha_cached.clear()
    return res

def enviar_exclusao_remessa(remessa: str) -> dict:
    payload = {"action": "excluir_remessa", "remessa": str(remessa).strip()}
    res = enviar_dados_apps_script(payload)
    carregar_dados_planilha_cached.clear()
    return res

def enviar_contagem_ciclica(registro: dict) -> dict:
    payload = {
        "action": "registrar_contagem_ciclica",
        "aba": ABA_CONTAGEM_CICLICA,
        "gid": GID_CONTAGEM_CICLICA,
        "registro": registro
    }
    res = enviar_dados_apps_script(payload)
    carregar_contagem_ciclica_cached.clear()
    return res

def enviar_importacao_estoque(linhas: list) -> dict:
    payload = {
        "action": "importar_estoque",
        "gid": GID_ESTOQUE,
        "linhas": linhas
    }
    res = enviar_dados_apps_script(payload)
    carregar_estoque_cached.clear()
    return res

def formatar_data_br(data_val):
    if data_val is None or pd.isna(data_val):
        return datetime.now().strftime("%d/%m/%Y")
    
    val_str = str(data_val).strip()
    if val_str in ["", "nan", "None", "00:00:00"]:
        return datetime.now().strftime("%d/%m/%Y")

    if len(val_str) == 10 and val_str[2] == "/" and val_str[5] == "/":
        return val_str

    try:
        dt = pd.to_datetime(val_str, errors="coerce", dayfirst=True)
        if pd.notna(dt):
            return dt.strftime("%d/%m/%Y")
    except Exception:
        pass

    if " " in val_str:
        partes = val_str.split(" ")
        for p in partes:
            if "/" in p and len(p) == 10:
                return p

    return datetime.now().strftime("%d/%m/%Y")

def injetar_atalho_teclado_tab():
    components.html("""
    <script>
    (function() {
        const parentDoc = window.parent.document;
        parentDoc.addEventListener('keydown', function(e) {
            if ((e.key === 'Tab' || e.key === 'Enter') && !e.shiftKey) {
                const active = parentDoc.activeElement;
                if (active && (active.tagName === 'INPUT' || active.tagName === 'TEXTAREA')) {
                    const downEvent = new KeyboardEvent('keydown', {
                        key: 'ArrowDown',
                        code: 'ArrowDown',
                        keyCode: 40,
                        which: 40,
                        bubbles: true,
                        cancelable: true
                    });
                    
                    if (e.key === 'Tab') {
                        e.preventDefault();
                        active.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', code: 'Enter', keyCode: 13, bubbles: true }));
                        setTimeout(() => {
                            parentDoc.dispatchEvent(downEvent);
                        }, 20);
                    }
                }
            }
        }, true);
    })();
    </script>
    """, height=0, width=0)

# --- 4. EXTRAÇÃO DO EXCEL (REMESSA & ESTOQUE) ---
def _ler_xlsx_via_xml(raw_bytes: bytes) -> pd.DataFrame:
    with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
        shared_strings = []
        if "xl/sharedStrings.xml" in zf.namelist():
            root_ss = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in root_ss:
                partes = [t.text or "" for t in si.iter() if t.tag.endswith("}t")]
                shared_strings.append("".join(partes))

        sheets = sorted(
            [n for n in zf.namelist() if n.startswith("xl/worksheets/sheet") and n.endswith(".xml")]
        )
        if not sheets:
            raise ValueError("Nenhuma worksheet encontrada no ZIP.")

        root_ws = ET.fromstring(zf.read(sheets[0]))

        def _col_to_idx(ref: str) -> int:
            letras = "".join(ch for ch in ref if ch.isalpha()).upper()
            idx = 0
            for ch in letras:
                idx = idx * 26 + (ord(ch) - ord("A") + 1)
            return max(0, idx - 1)

        linhas_dict = {}
        max_col = 0

        for row_elem in root_ws.iter():
            if not row_elem.tag.endswith("}row"):
                continue
            r_attr = row_elem.attrib.get("r")
            r_idx = int(r_attr) - 1 if r_attr and r_attr.isdigit() else len(linhas_dict)
            linha_vals = {}

            for c_elem in row_elem:
                if not c_elem.tag.endswith("}c"):
                    continue
                ref = c_elem.attrib.get("r", "")
                c_idx = _col_to_idx(ref) if ref else len(linha_vals)
                t_attr = c_elem.attrib.get("t", "")

                val_str = ""
                if t_attr == "inlineStr":
                    partes = [t.text or "" for t in c_elem.iter() if t.tag.endswith("}t")]
                    val_str = "".join(partes)
                else:
                    v_elem = next((child for child in c_elem if child.tag.endswith("}v")), None)
                    if v_elem is not None and v_elem.text is not None:
                        raw_v = v_elem.text.strip()
                        if t_attr == "s" and raw_v.isdigit():
                            s_idx = int(raw_v)
                            val_str = shared_strings[s_idx] if s_idx < len(shared_strings) else raw_v
                        else:
                            val_str = raw_v

                linha_vals[c_idx] = val_str
                if c_idx + 1 > max_col:
                    max_col = c_idx + 1

            if linha_vals:
                linhas_dict[r_idx] = linha_vals

        if not linhas_dict or max_col == 0:
            return pd.DataFrame()

        grade = []
        for r_idx in sorted(linhas_dict.keys()):
            row_map = linhas_dict[r_idx]
            grade.append([row_map.get(c, "") for c in range(max_col)])

        return pd.DataFrame(grade, dtype=str)

def _ler_excel_resiliente(uploaded_file) -> pd.DataFrame:
    nome = (getattr(uploaded_file, "name", "") or "").lower()
    uploaded_file.seek(0)
    raw_bytes = uploaded_file.read()
    uploaded_file.seek(0)

    engine_pref = "xlrd" if nome.endswith(".xls") and not nome.endswith(".xlsx") else "openpyxl"
    try:
        return pd.read_excel(io.BytesIO(raw_bytes), header=None, dtype=str, engine=engine_pref)
    except TypeError:
        pass
    except Exception:
        if engine_pref == "openpyxl":
            try:
                return pd.read_excel(io.BytesIO(raw_bytes), header=None, dtype=str, engine="xlrd")
            except Exception:
                pass

    try:
        from openpyxl import load_workbook
        wb = load_workbook(io.BytesIO(raw_bytes), read_only=True, data_only=True)
        ws = wb.active
        linhas = []
        for row in ws.iter_rows(values_only=True):
            linhas.append(["" if v is None else str(v) for v in row])
        wb.close()
        if linhas:
            max_cols = max(len(r) for r in linhas)
            linhas_norm = [r + [""] * (max_cols - len(r)) for r in linhas]
            return pd.DataFrame(linhas_norm, dtype=str)
    except Exception:
        pass

    try:
        df_xml = _ler_xlsx_via_xml(raw_bytes)
        if not df_xml.empty:
            return df_xml
    except Exception:
        pass

    for enc in ("utf-8-sig", "latin1"):
        try:
            txt = raw_bytes.decode(enc)
            if "<table" in txt.lower():
                tabelas = pd.read_html(io.StringIO(txt))
                if tabelas:
                    return tabelas[0].astype(str)
            return pd.read_csv(io.StringIO(txt), header=None, dtype=str, sep=None, engine="python")
        except Exception:
            continue

    return pd.DataFrame()

def extrair_excel(uploaded_file):
    itens = []
    df_raw = _ler_excel_resiliente(uploaded_file)
    if df_raw.empty:
        return itens
    
    linha_cabecalho = None
    idx_col_prod = None
    idx_col_desc = None
    idx_col_qtd = None

    for r_idx in range(min(50, len(df_raw))):
        linha = df_raw.iloc[r_idx]
        linha_limpa = [str(val).strip().lower() for val in linha.dropna()]
        texto_linha = " ".join(linha_limpa)

        if any(termo in texto_linha for termo in ["produto", "código", "codigo", "item"]):
            linha_cabecalho = r_idx
            
            for c_idx, val in enumerate(linha):
                if pd.isna(val):
                    continue
                v = str(val).strip().lower()
                
                if any(k in v for k in ["produto", "código", "codigo", "item"]) and idx_col_prod is None:
                    idx_col_prod = c_idx
                elif any(k in v for k in ["descri", "nome", "especifica"]) and idx_col_desc is None:
                    idx_col_desc = c_idx
                elif any(k in v for k in ["quant", "qtd"]) and not any(k in v for k in ["lote", "série", "serie"]):
                    idx_col_qtd = c_idx
            break

    if linha_cabecalho is None:
        return itens

    if idx_col_prod is None:
        idx_col_prod = 0
    if idx_col_desc is None and len(df_raw.columns) > 1:
        idx_col_desc = 1

    for r_idx in range(linha_cabecalho + 1, len(df_raw)):
        linha = df_raw.iloc[r_idx]

        if linha.dropna().empty:
            continue

        cod = str(linha.iloc[idx_col_prod]).strip() if idx_col_prod < len(linha) and pd.notna(linha.iloc[idx_col_prod]) else ""
        desc = str(linha.iloc[idx_col_desc]).strip() if idx_col_desc is not None and idx_col_desc < len(linha) and pd.notna(linha.iloc[idx_col_desc]) else ""

        cod_lower = cod.lower()
        if not cod or cod_lower in ["none", "nan", "total", "subtotal", "produto", "código", "codigo", ""]:
            continue

        qtd = 0.0
        if idx_col_qtd is not None and idx_col_qtd < len(linha) and pd.notna(linha.iloc[idx_col_qtd]):
            qtd_str = str(linha.iloc[idx_col_qtd]).strip().replace(".", "").replace(",", ".")
            try:
                qtd = float(qtd_str)
            except ValueError:
                qtd = 0.0
        else:
            for val in reversed(linha):
                if pd.notna(val):
                    val_str = str(val).strip().replace(".", "").replace(",", ".")
                    try:
                        qtd = float(val_str)
                        break
                    except ValueError:
                        continue

        itens.append({
            "Produto": cod,
            "Descricao": desc if desc.lower() not in ["none", "nan"] else "",
            "Quantidade": qtd
        })

    return itens

def _parse_num_excel(val) -> float:
    if val is None or pd.isna(val):
        return 0.0
    s = str(val).replace("\xa0", "").strip()
    s = re.sub(r"[^0-9,.\-]", "", s)
    if s in ["", "-", ",", "."]:
        return 0.0
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return 0.0

def extrair_excel_estoque(uploaded_file):
    itens = []
    total_lidos = 0
    total_ignorados = 0
    df_raw = _ler_excel_resiliente(uploaded_file)
    if df_raw.empty:
        return itens, 0, 0

    linha_cabecalho = None
    col_map = {
        "Produto": None,
        "Descricao": None,
        "Grupo": None,
        "Un": None,
        "Estoque_Fisico": None,
        "Saida_em_Processo": None,
        "Entrada_em_Processo": None,
        "Estoque_Real": None,
        "Saida_Reservada": None,
        "Saida_Nao_Baixa_Estoque": None,
        "Em_Inventario": None,
    }

    for r_idx in range(min(50, len(df_raw))):
        linha = df_raw.iloc[r_idx]
        texto_linha = " ".join([_normalizar_texto_grupo(val) for val in linha if str(val).strip()])
        if any(t in texto_linha for t in ["PRODUTO", "CODIGO", "SKU"]):
            linha_cabecalho = r_idx
            for c_idx, val in enumerate(linha):
                if pd.isna(val):
                    continue
                v = _normalizar_texto_grupo(val)
                if not v:
                    continue
                if col_map["Produto"] is None and any(k in v for k in ["PRODUTO", "CODIGO", "SKU"]):
                    col_map["Produto"] = c_idx
                elif col_map["Descricao"] is None and any(k in v for k in ["DESCRICAO", "NOME", "ESPECIFICA"]):
                    col_map["Descricao"] = c_idx
                elif col_map["Grupo"] is None and any(k in v for k in ["GRUPO", "CATEGORIA", "FAMILIA"]):
                    col_map["Grupo"] = c_idx
                elif col_map["Un"] is None and v in ["UN", "UND", "UNID", "UNIDADE"]:
                    col_map["Un"] = c_idx
                elif col_map["Saida_em_Processo"] is None and "SAIDA" in v and "PROCESSO" in v:
                    col_map["Saida_em_Processo"] = c_idx
                elif col_map["Entrada_em_Processo"] is None and "ENTRADA" in v and "PROCESSO" in v:
                    col_map["Entrada_em_Processo"] = c_idx
                elif col_map["Estoque_Real"] is None and "ESTOQUE" in v and "REAL" in v:
                    col_map["Estoque_Real"] = c_idx
                elif col_map["Saida_Reservada"] is None and "SAIDA" in v and "RESERV" in v:
                    col_map["Saida_Reservada"] = c_idx
                elif col_map["Saida_Nao_Baixa_Estoque"] is None and "NAO BAIXA" in v:
                    col_map["Saida_Nao_Baixa_Estoque"] = c_idx
                elif col_map["Em_Inventario"] is None and "INVENTARIO" in v:
                    col_map["Em_Inventario"] = c_idx
                elif col_map["Estoque_Fisico"] is None and any(k in v for k in ["ESTOQUE FISICO", "ESTOQUE", "SALDO", "QUANT", "QTD"]):
                    col_map["Estoque_Fisico"] = c_idx
            break

    if linha_cabecalho is None:
        return itens, 0, 0

    if col_map["Produto"] is None:
        col_map["Produto"] = 0
    if col_map["Descricao"] is None and len(df_raw.columns) > 1:
        col_map["Descricao"] = 1
    if col_map["Grupo"] is None and len(df_raw.columns) > 2:
        col_map["Grupo"] = 2

    def _get_cell(linha, idx):
        if idx is None or idx >= len(linha) or pd.isna(linha.iloc[idx]):
            return ""
        return str(linha.iloc[idx]).strip()

    for r_idx in range(linha_cabecalho + 1, len(df_raw)):
        linha = df_raw.iloc[r_idx]
        if linha.dropna().empty:
            continue

        cod = _get_cell(linha, col_map["Produto"]).replace(".0", "")
        if not cod or cod.lower() in ["none", "nan", "total", "subtotal", "produto", "codigo", "código", ""]:
            continue

        total_lidos += 1
        grupo_raw = _get_cell(linha, col_map["Grupo"]) or "GERAL"
        grupo_norm = _normalizar_texto_grupo(grupo_raw)

        if grupo_norm not in GRUPOS_ESTOQUE_PERMITIDOS:
            total_ignorados += 1
            continue

        desc = _get_cell(linha, col_map["Descricao"])
        un = _get_cell(linha, col_map["Un"]) or "UN"

        itens.append({
            "Produto": cod,
            "Descricao": "" if desc.lower() in ["none", "nan"] else desc,
            "Grupo": grupo_raw.upper(),
            "Un": "" if un.lower() in ["none", "nan"] else un.upper(),
            "Estoque_Fisico": _parse_num_excel(_get_cell(linha, col_map["Estoque_Fisico"])),
            "Saida_em_Processo": _parse_num_excel(_get_cell(linha, col_map["Saida_em_Processo"])),
            "Entrada_em_Processo": _parse_num_excel(_get_cell(linha, col_map["Entrada_em_Processo"])),
            "Estoque_Real": _parse_num_excel(_get_cell(linha, col_map["Estoque_Real"])),
            "Saida_Reservada": _parse_num_excel(_get_cell(linha, col_map["Saida_Reservada"])),
            "Saida_Nao_Baixa_Estoque": _parse_num_excel(_get_cell(linha, col_map["Saida_Nao_Baixa_Estoque"])),
            "Em_Inventario": _parse_num_excel(_get_cell(linha, col_map["Em_Inventario"])),
        })

    return itens, total_lidos, total_ignorados

def gerar_cronograma_ciclico_3_meses(df_estoque: pd.DataFrame, data_inicio: datetime, codigos_contados: set = None) -> pd.DataFrame:
    if df_estoque.empty:
        return pd.DataFrame()

    if codigos_contados is None:
        codigos_contados = set()

    df_ord = df_estoque.drop_duplicates(subset=["produto"], keep="last").copy()
    df_ord["Status Contagem"] = df_ord["produto"].apply(
        lambda p: "✅ Contado" if _chave_produto(p) in codigos_contados else "⏳ Pendente"
    )

    hoje = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    dias_uteis_ciclo = []
    for i in range(90):
        d = data_inicio + timedelta(days=i)
        if d.weekday() < 5:
            dias_uteis_ciclo.append(d)

    if not dias_uteis_ciclo:
        return pd.DataFrame()

    dias_uteis_futuros = [d for d in dias_uteis_ciclo if d >= hoje]
    if not dias_uteis_futuros:
        dias_uteis_futuros = [dias_uteis_ciclo[-1]]

    dias_semana_pt = {0: "Segunda", 1: "Terça", 2: "Quarta", 3: "Quinta", 4: "Sexta"}

    df_contados = df_ord[df_ord["Status Contagem"] == "✅ Contado"].sort_values(by=["grupo", "produto"]).reset_index(drop=True)
    df_pendentes = df_ord[df_ord["Status Contagem"] == "⏳ Pendente"].sort_values(by=["grupo", "produto"]).reset_index(drop=True)

    if not df_pendentes.empty:
        n_fut = len(dias_uteis_futuros)
        datas_p, dias_sem_p = [], []
        for idx in range(len(df_pendentes)):
            dt_alvo = dias_uteis_futuros[idx % n_fut]
            datas_p.append(dt_alvo.strftime("%d/%m/%Y"))
            dias_sem_p.append(dias_semana_pt[dt_alvo.weekday()])
        df_pendentes["Data Prevista"] = datas_p
        df_pendentes["Dia da Semana"] = dias_sem_p

    if not df_contados.empty:
        n_all = len(dias_uteis_ciclo)
        datas_c, dias_sem_c = [], []
        for idx in range(len(df_contados)):
            dt_alvo = dias_uteis_ciclo[idx % n_all]
            datas_c.append(dt_alvo.strftime("%d/%m/%Y"))
            dias_sem_c.append(dias_semana_pt[dt_alvo.weekday()])
        df_contados["Data Prevista"] = datas_c
        df_contados["Dia da Semana"] = dias_sem_c

    df_final = pd.concat([df_pendentes, df_contados], ignore_index=True)
    return df_final

# --- 5. NAVEGAÇÃO SUPERIOR ENVOLVIDA EM CONTAINER (TOP BAR SLIM) ---
if "menu_selecionado" not in st.session_state:
    st.session_state.menu_selecionado = "Dashboard de Resumo"

opcoes_menu = [
    ("📊 Dashboard", "Dashboard de Resumo"),
    ("📥 Importar", "Importar Remessa"),
    ("🖨️ Folha", "Folha de Impressão Cega"),
    ("🔍 Conferir", "Digitar Conferência Cega"),
    ("🛒 Compras", "Gestão de Compras"),
    ("🔁 Cíclica", "Contagem Cíclica"),
    ("👤 Equipe", "Cadastrar Novo Conferente")
]

img_b64 = carregar_imagem_base64("Logotipo.png")
if img_b64:
    logo_html = f'<img src="data:image/png;base64,{img_b64}" class="brand-logo-img" alt="Logo">'
else:
    logo_html = '<div class="brand-logo-icon">📦</div>'

with st.container(border=True):
    st.markdown('<div class="topbar-wrapper-marker" style="display:none;"></div>', unsafe_allow_html=True)
    
    col_brand, c1, c2, c3, c4, c5, c6, c7, col_sync = st.columns(
        [1.8, 1.0, 0.9, 0.85, 0.9, 0.9, 0.85, 0.9, 0.4],
        vertical_alignment="center"
    )

    with col_brand:
        st.markdown(f"""
        <div class="brand-box">
            {logo_html}
            <div class="brand-text-col">
                <span class="brand-title">ESTOQUE & CONFERÊNCIA</span>
                <span class="brand-subtitle">Gestão Integrada</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    nav_cols = [c1, c2, c3, c4, c5, c6, c7]
    for idx, (label_icone, chave_menu) in enumerate(opcoes_menu):
        with nav_cols[idx]:
            is_active = (st.session_state.menu_selecionado == chave_menu)
            classe_css = "nav-btn-active" if is_active else "nav-btn-inactive"
            
            st.markdown(f'<div class="{classe_css}">', unsafe_allow_html=True)
            if st.button(label_icone, key=f"nav_top_{chave_menu}", use_container_width=True):
                if st.session_state.menu_selecionado != chave_menu:
                    st.session_state.menu_selecionado = chave_menu
                    st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

    with col_sync:
        st.markdown('<div class="nav-btn-sync">', unsafe_allow_html=True)
        if st.button("🔄", key="btn_top_sync", help="Sincronizar dados com a planilha Google", use_container_width=True):
            carregar_dados_planilha_cached.clear()
            carregar_estoque_cached.clear()
            carregar_contagem_ciclica_cached.clear()
            carregar_lista_conferentes.clear()
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

menu = st.session_state.menu_selecionado

# ==============================================================================
# OPÇÃO: DASHBOARD DE RESUMO (ALTAIR COM PALETA CORPORATIVA SLATE/INDIGO)
# ==============================================================================
if menu == "Dashboard de Resumo":
    st.markdown('<div class="main-title">📊 Resumo Gerencial de Conferência Cega</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Monitoramento de produtividade, divergências e acuracidade em tempo real.</div>', unsafe_allow_html=True)

    with st.spinner("Compilando indicadores..."):
        df_raw = carregar_dados_planilha()

    if df_raw.empty:
        st.info("Nenhum registro encontrado na aba Conferencia para gerar o resumo.")
    else:
        df = df_raw.copy()
        
        data_col = df["data_importacao"] if "data_importacao" in df.columns else pd.Series(index=df.index, dtype=str)
        dt_parsed = pd.to_datetime(data_col, format="%d/%m/%Y", errors="coerce")
        dt_parsed = dt_parsed.fillna(pd.to_datetime(data_col, errors="coerce", dayfirst=True))
        dt_parsed = pd.to_datetime(dt_parsed, errors="coerce").fillna(pd.Timestamp.now().normalize())
        
        df["dt_parsed"] = pd.to_datetime(dt_parsed, errors="coerce")

        df["ano"] = df["dt_parsed"].dt.year.astype(str)
        df["mes_num"] = df["dt_parsed"].dt.month
        df["mes_nome"] = df["dt_parsed"].dt.strftime("%B")
        df["mes_ano"] = df["dt_parsed"].dt.strftime("%m/%Y")
        df["ano_mes_sort"] = df["dt_parsed"].dt.strftime("%Y-%m")
        df["dia_str"] = df["dt_parsed"].dt.strftime("%d/%m/%Y")

        df["quantidade"] = pd.to_numeric(df.get("quantidade", 0), errors="coerce").fillna(0.0)
        df["conferencia"] = pd.to_numeric(df.get("conferencia", None), errors="coerce")
        df["divergencia"] = pd.to_numeric(df.get("divergencia", None), errors="coerce")

        col_f1, col_f2 = st.columns([2, 2])
        with col_f1:
            confs_unicos = sorted([str(c).strip() for c in df.get("conferente", pd.Series()).dropna().unique() if str(c).strip() != ""])
            lista_confs = ["TODOS"] + confs_unicos
            filtro_conf = st.selectbox("Filtrar por Conferente:", lista_confs)
        with col_f2:
            remessas_unicas = sorted([str(r).strip() for r in df.get("remessa", pd.Series()).dropna().unique() if str(r).strip() not in ["", "nan", "None"]])
            remessas_todas = ["TODAS"] + remessas_unicas
            filtro_rem = st.selectbox("Filtrar por Remessa:", remessas_todas)

        df_filtrado = df.copy()
        if filtro_conf != "TODOS" and "conferente" in df_filtrado.columns:
            df_filtrado = df_filtrado[df_filtrado["conferente"] == filtro_conf]
        if filtro_rem != "TODAS" and "remessa" in df_filtrado.columns:
            df_filtrado = df_filtrado[df_filtrado["remessa"] == filtro_rem]

        total_remessas = df_filtrado["remessa"].nunique() if "remessa" in df_filtrado.columns else 0
        total_itens = len(df_filtrado)
        itens_conferidos = df_filtrado[df_filtrado["conferencia"].notna()]
        total_conferidos = len(itens_conferidos)
        
        itens_sem_erro = df_filtrado[df_filtrado["divergencia"] == 0]
        itens_com_erro = df_filtrado[(df_filtrado["divergencia"].notna()) & (df_filtrado["divergencia"] != 0)]
        
        taxa_acuracia = (len(itens_sem_erro) / total_conferidos * 100) if total_conferidos > 0 else 100.0

        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-card" style="border-top: 3px solid #1d4ed8;">
                <span>Remessas Auditadas</span>
                <strong>{total_remessas}</strong>
            </div>
            <div class="metric-card" style="border-top: 3px solid #64748b;">
                <span>Itens Conferidos</span>
                <strong>{total_conferidos} de {total_itens}</strong>
            </div>
            <div class="metric-card" style="border-top: 3px solid {'#059669' if taxa_acuracia >= 98 else '#dc2626'};">
                <span>Acuracidade Físico x Remessa</span>
                <strong style="color: {'#059669' if taxa_acuracia >= 98 else '#dc2626'};">{taxa_acuracia:.1f}%</strong>
            </div>
            <div class="metric-card" style="border-top: 3px solid {'#dc2626' if len(itens_com_erro) > 0 else '#059669'};">
                <span>Itens com Divergência</span>
                <strong style="color: {'#dc2626' if len(itens_com_erro) > 0 else '#059669'};">{len(itens_com_erro)}</strong>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.write("---")

        col_g1, col_g2 = st.columns(2)

        # ----------------- GRÁFICO 1: SOMA DE UNIDADES CONFERIDAS POR MÊS -----------------
        with col_g1:
            st.markdown("##### 📅 Unidades Conferidas por Mês")
            
            df_conferidos_base = df_filtrado[df_filtrado["conferencia"].notna()].copy()
            anos_disponiveis = sorted(df_conferidos_base["ano"].dropna().unique().tolist(), reverse=True)
            
            if anos_disponiveis:
                ano_atual_str = str(datetime.now().year)
                idx_ano_default = anos_disponiveis.index(ano_atual_str) if ano_atual_str in anos_disponiveis else 0
                
                filtro_ano_graf1 = st.selectbox(
                    "Filtrar Ano do Gráfico:",
                    ["TODOS OS ANOS"] + anos_disponiveis,
                    index=idx_ano_default + 1 if ano_atual_str in anos_disponiveis else 0,
                    key="sel_ano_graf1"
                )
                
                if filtro_ano_graf1 != "TODOS OS ANOS":
                    df_graf_mes_base = df_conferidos_base[df_conferidos_base["ano"] == filtro_ano_graf1]
                else:
                    df_graf_mes_base = df_conferidos_base
            else:
                df_graf_mes_base = df_conferidos_base

            df_mes = (
                df_graf_mes_base.groupby(["ano_mes_sort", "mes_ano"], as_index=False)["conferencia"]
                .sum()
                .rename(columns={"conferencia": "Unidades"})
                .sort_values("ano_mes_sort")
            )

            if not df_mes.empty:
                max_val_mes = float(df_mes["Unidades"].max() * 1.18) if df_mes["Unidades"].max() > 0 else 10.0
                barras_mes = alt.Chart(df_mes).mark_bar(color="#1d4ed8", cornerRadiusTopLeft=5, cornerRadiusTopRight=5).encode(
                    x=alt.X("mes_ano:N", title="Mês/Ano", sort=alt.SortField(field="ano_mes_sort", order="ascending"), axis=alt.Axis(labelAngle=0, labelColor="#64748b", titleColor="#475569")),
                    y=alt.Y("Unidades:Q", title="Unidades Conferidas", scale=alt.Scale(domain=[0, max_val_mes]), axis=alt.Axis(labelColor="#64748b", titleColor="#475569"))
                )
                textos_mes = barras_mes.mark_text(
                    align="center",
                    baseline="bottom",
                    dy=-4,
                    fontSize=11,
                    fontWeight=600,
                    color="#0f172a"
                ).encode(
                    text=alt.Text("Unidades:Q", format=",.0f")
                )
                chart_mes = (barras_mes + textos_mes).properties(height=260)
                st.altair_chart(chart_mes, use_container_width=True)
            else:
                st.info("Sem dados suficientes para a evolução mensal no filtro selecionado.")

        # ----------------- GRÁFICO 2: SOMA DE UNIDADES CONFERIDAS POR DIA -----------------
        with col_g2:
            st.markdown("##### 📊 Unidades Conferidas por Dia")
            
            meses_anos_disponiveis = (
                df_conferidos_base[["ano_mes_sort", "mes_ano"]]
                .drop_duplicates()
                .sort_values("ano_mes_sort", ascending=False)
            )

            if not meses_anos_disponiveis.empty:
                lista_opcoes_mes_ano = meses_anos_disponiveis["mes_ano"].tolist()
                mes_ano_atual = datetime.now().strftime("%m/%Y")
                idx_mes_default = lista_opcoes_mes_ano.index(mes_ano_atual) if mes_ano_atual in lista_opcoes_mes_ano else 0

                filtro_mes_ano_dia = st.selectbox(
                    "Filtrar Mês/Ano Específico:",
                    lista_opcoes_mes_ano,
                    index=idx_mes_default,
                    key="sel_mes_ano_graf2"
                )

                df_graf_dia_base = df_conferidos_base[df_conferidos_base["mes_ano"] == filtro_mes_ano_dia]
            else:
                df_graf_dia_base = df_conferidos_base

            df_dia = (
                df_graf_dia_base.groupby(["dt_parsed", "dia_str"], as_index=False)["conferencia"]
                .sum()
                .rename(columns={"conferencia": "Unidades"})
                .sort_values("dt_parsed")
            )

            if not df_dia.empty:
                max_val_dia = float(df_dia["Unidades"].max() * 1.18) if df_dia["Unidades"].max() > 0 else 10.0
                barras_dia = alt.Chart(df_dia).mark_bar(color="#0f172a", cornerRadiusTopLeft=5, cornerRadiusTopRight=5).encode(
                    x=alt.X("dia_str:N", title=f"Data ({filtro_mes_ano_dia if 'filtro_mes_ano_dia' in locals() else 'Período'})", sort=alt.SortField(field="dt_parsed", order="ascending"), axis=alt.Axis(labelAngle=-45, labelColor="#64748b", titleColor="#475569")),
                    y=alt.Y("Unidades:Q", title="Unidades Conferidas", scale=alt.Scale(domain=[0, max_val_dia]), axis=alt.Axis(labelColor="#64748b", titleColor="#475569"))
                )
                textos_dia = barras_dia.mark_text(
                    align="center",
                    baseline="bottom",
                    dy=-4,
                    fontSize=11,
                    fontWeight=600,
                    color="#0f172a"
                ).encode(
                    text=alt.Text("Unidades:Q", format=",.0f")
                )
                chart_dia = (barras_dia + textos_dia).properties(height=260)
                st.altair_chart(chart_dia, use_container_width=True)
            else:
                st.info("Sem conferências realizadas no Mês/Ano selecionado.")

        st.write("---")
        col_e1, col_e2 = st.columns(2)

        # ----------------- DIAGNÓSTICO PÓS-SOMA DAS UNIDADES CONFERIDAS -----------------
        with col_e1:
            st.markdown("##### ⚠️ Diagnóstico Geral de Divergências (Pós-Soma)")
            
            df_soma_diag = (
                df_filtrado.groupby(["remessa", "produto", "descricao"], as_index=False)
                .agg(
                    qtd_esperada=("quantidade", "sum"),
                    qtd_conferida=("conferencia", "sum"),
                    tem_conferencia=("conferencia", lambda s: s.notna().any()),
                    div_soma=("divergencia", "sum"),
                )
            )

            def classificar_erro_pos_soma(row):
                if not row["tem_conferencia"]:
                    return "Pendente"
                div_calc = row["qtd_conferida"] - row["qtd_esperada"]
                if abs(div_calc) < 1e-9:
                    return "Sem Divergência"
                elif div_calc < 0:
                    return "Falta Física"
                else:
                    return "Sobra Física"

            df_soma_diag["Diagnóstico"] = df_soma_diag.apply(classificar_erro_pos_soma, axis=1)
            df_resumo_erros = (
                df_soma_diag.groupby("Diagnóstico", as_index=False)
                .agg(
                    Qtd_Itens=("produto", "count"),
                    Unidades_Conferidas=("qtd_conferida", "sum"),
                )
            )
            total_un_diag = df_resumo_erros["Unidades_Conferidas"].sum()
            if total_un_diag > 0:
                df_resumo_erros["Percentual (%)"] = ((df_resumo_erros["Unidades_Conferidas"] / total_un_diag) * 100).round(1)
            else:
                df_resumo_erros["Percentual (%)"] = ((df_resumo_erros["Qtd_Itens"] / max(1, len(df_soma_diag))) * 100).round(1)

            st.dataframe(
                df_resumo_erros,
                column_config={
                    "Diagnóstico": "Diagnóstico",
                    "Qtd_Itens": st.column_config.NumberColumn("Qtd. Itens", format="%d"),
                    "Unidades_Conferidas": st.column_config.NumberColumn("Unidades Conferidas", format="%.2f"),
                    "Percentual (%)": st.column_config.NumberColumn("Percentual", format="%.1f%%")
                },
                hide_index=True,
                use_container_width=True
            )

        with col_e2:
            st.markdown("##### 🏷️ Ranking de Produtos com Maior Divergência")
            df_erros_itens = df_filtrado[df_filtrado["divergencia"].fillna(0) != 0].copy()
            
            if not df_erros_itens.empty and "produto" in df_erros_itens.columns:
                df_top_erros = df_erros_itens.groupby(["produto", "descricao"])["divergencia"].count().reset_index(name="Ocorrências")
                df_top_erros = df_top_erros.sort_values("Ocorrências", ascending=False).head(10)
                st.dataframe(
                    df_top_erros,
                    column_config={
                        "produto": "Código",
                        "descricao": "Descrição do Produto",
                        "Ocorrências": st.column_config.NumberColumn("Qtd. Divergências", format="%d")
                    },
                    hide_index=True,
                    use_container_width=True
                )
            else:
                st.success("🎉 Nenhuma divergência registrada no filtro atual!")

        st.write("---")
        st.markdown("##### 📦 Quantidade Total dos Produtos Conferidos no Mês")

        col_tm1, col_tm2 = st.columns([2, 3])
        with col_tm1:
            opcoes_mes_tabela = (
                df_conferidos_base[["ano_mes_sort", "mes_ano"]]
                .drop_duplicates()
                .sort_values("ano_mes_sort", ascending=False)["mes_ano"]
                .tolist()
            )
            mes_padrao_tab = datetime.now().strftime("%m/%Y")
            idx_tab_def = opcoes_mes_tabela.index(mes_padrao_tab) if mes_padrao_tab in opcoes_mes_tabela else 0
            mes_selecionado_tab = st.selectbox(
                "Selecione o Mês/Ano:",
                opcoes_mes_tabela if opcoes_mes_tabela else [mes_padrao_tab],
                index=idx_tab_def if opcoes_mes_tabela else 0,
                key="sel_mes_tabela_produtos"
            )

        df_prod_mes = df_conferidos_base[df_conferidos_base["mes_ano"] == mes_selecionado_tab].copy()
        if not df_prod_mes.empty:
            df_tot_prod_mes = (
                df_prod_mes.groupby(["produto", "descricao"], as_index=False)
                .agg(
                    Qtd_Total_Conferida=("conferencia", "sum"),
                    Qtd_Esperada_Remessas=("quantidade", "sum"),
                    Ocorrencias=("produto", "count")
                )
                .sort_values("Qtd_Total_Conferida", ascending=False)
            )
            with col_tm2:
                total_un_mes = df_tot_prod_mes["Qtd_Total_Conferida"].sum()
                st.markdown(f"""
                <div class="metric-container" style="margin-bottom: 6px;">
                    <div class="metric-card" style="border-top: 3px solid #1d4ed8;">
                        <span>SKUs Conferidos ({mes_selecionado_tab})</span>
                        <strong>{len(df_tot_prod_mes)}</strong>
                    </div>
                    <div class="metric-card" style="border-top: 3px solid #059669;">
                        <span>Volume Total Conferido</span>
                        <strong>{total_un_mes:,.2f}</strong>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            st.dataframe(
                df_tot_prod_mes,
                column_config={
                    "produto": "Código",
                    "descricao": "Descrição do Produto",
                    "Qtd_Total_Conferida": st.column_config.NumberColumn("Qtd. Total Conferida", format="%.2f"),
                    "Qtd_Esperada_Remessas": st.column_config.NumberColumn("Qtd. Remessa", format="%.2f"),
                    "Ocorrencias": st.column_config.NumberColumn("Conferências no Mês", format="%d")
                },
                hide_index=True,
                use_container_width=True
            )
        else:
            st.info(f"Nenhum produto conferido encontrado para o mês {mes_selecionado_tab}.")

# ==============================================================================
# OPÇÃO: IMPORTAR REMESSA (Aba Conferencia) - COM BLOQUEIO DE DUPLICIDADE
# ==============================================================================
elif menu == "Importar Remessa":
    st.markdown('<div class="main-title">📥 Importação de Remessa</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        num_remessa = st.text_input("Número da Remessa *", placeholder="Ex: 268326")
    with col2:
        nome_local_input = st.text_input("Local / Estoque de Destino *", placeholder="Ex: S.R. EMBALAGENS")

    arquivo_excel = st.file_uploader("Selecione o arquivo da Remessa", type=["xlsx", "xls"])

    if st.button("Processar e Salvar", type="primary"):
        if not num_remessa or not nome_local_input or not arquivo_excel:
            st.error("Preencha todos os campos obrigatórios e anexe o arquivo.")
        else:
            remessa_limpa = str(num_remessa).strip()
            nome_local = str(nome_local_input).strip().upper()

            with st.spinner("Verificando se a remessa já existe na base..."):
                df_existente = carregar_dados_planilha()
                remessas_cadastradas = []
                if not df_existente.empty and "remessa" in df_existente.columns:
                    remessas_cadastradas = [
                        str(r).strip() for r in df_existente["remessa"].dropna().unique()
                        if str(r).strip() not in ["", "nan", "None"]
                    ]

            if remessa_limpa in remessas_cadastradas:
                st.error(f"⛔ **Importação Bloqueada:** O número de remessa **{remessa_limpa}** já existe na aba Conferencia. Se precisar reimportá-la, acesse a aba 'Conferir' e exclua a remessa antiga primeiro.")
            else:
                with st.spinner("Processando linhas a partir da coluna 'Produto'..."):
                    itens = extrair_excel(arquivo_excel)

                if not itens:
                    st.warning("Nenhum item válido encontrado no arquivo. Verifique se o cabeçalho possui a coluna 'Produto' ou 'Código'.")
                else:
                    data_importacao = datetime.now().strftime("%d/%m/%Y")
                    
                    linhas_para_sheets = []
                    for item in itens:
                        linhas_para_sheets.append([
                            remessa_limpa,
                            nome_local,
                            data_importacao,
                            str(item["Produto"]).strip(),
                            str(item["Descricao"]).strip(),
                            float(item["Quantidade"]),
                            "",
                            "",
                            "",
                            ""
                        ])

                    with st.spinner("Gravando linhas na aba Conferencia..."):
                        res = enviar_importacao_planilha(linhas_para_sheets)
                        if res.get("status") == "success":
                            st.success(f"✅ {len(linhas_para_sheets)} itens gravados com sucesso para a remessa **{remessa_limpa}** (Estoque: **{nome_local}**)!")
                            df_preview = pd.DataFrame(itens)
                            st.dataframe(df_preview, use_container_width=True)
                        else:
                            st.error(f"Erro: {res.get('message', 'Falha ao processar requisição')}")

# ==============================================================================
# OPÇÃO: FOLHA DE IMPRESSÃO CEGA (ECONÔMICA)
# ==============================================================================
elif menu == "Folha de Impressão Cega":
    st.markdown('<div class="main-title">🖨️ Folha de Separação / Contagem Cega</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Gere a folha física com formato compacto para economia de papel.</div>', unsafe_allow_html=True)

    with st.spinner("Consultando dados..."):
        df = carregar_dados_planilha()

    if df.empty:
        st.info("Nenhuma remessa encontrada na aba Conferencia.")
    else:
        remessas_disponiveis = [
            str(r).strip() for r in df["remessa"].dropna().unique().tolist()
            if str(r).strip() not in ["", "nan", "None"]
        ]
        remessa_selecionada = st.selectbox("Selecione a Remessa para Gerar a Impressão:", [""] + remessas_disponiveis)

        if remessa_selecionada:
            remessa_busca = str(remessa_selecionada).strip()
            dados_remessa = df[df["remessa"].astype(str).str.strip() == remessa_busca].copy()

            if dados_remessa.empty:
                st.warning("Nenhum item localizado para a remessa selecionada.")
            else:
                data_cad = formatar_data_br(dados_remessa["data_importacao"].iloc[0])
                local_cad = str(dados_remessa["local"].iloc[0]).upper()

                linhas_tabela = ""
                for _, row in dados_remessa.iterrows():
                    cod_item = str(row.get('produto', ''))
                    desc_item = str(row.get('descricao', ''))
                    linhas_tabela += (
                        "<tr>"
                        f"<td style='border: 1px solid #94a3b8; padding: 4px 6px; font-weight: 700; font-size: 9.5px; color: #0f172a;'>{cod_item}</td>"
                        f"<td style='border: 1px solid #94a3b8; padding: 4px 6px; font-size: 9.5px; line-height: 1.2; color: #334155;'>{desc_item}</td>"
                        "<td style='border: 1px solid #94a3b8; padding: 4px 6px; height: 22px;'></td>"
                        "</tr>"
                    )

                documento_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            color: #0f172a;
            margin: 0;
            padding: 4px;
            background-color: #ffffff;
        }}
        .header-box {{
            border-bottom: 2px solid #1d4ed8;
            padding-bottom: 6px;
            margin-bottom: 8px;
        }}
        .header-title {{
            font-size: 13.5px;
            font-weight: 800;
            margin: 0 0 3px 0;
            color: #1d4ed8;
            letter-spacing: 0.2px;
            text-transform: uppercase;
        }}
        .header-meta {{
            display: flex;
            gap: 16px;
            font-size: 10px;
            color: #475569;
            font-weight: 600;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 6px;
        }}
        th {{
            border: 1px solid #1d4ed8;
            background-color: #eff6ff;
            padding: 5px 6px;
            font-size: 10px;
            text-align: left;
            font-weight: 700;
            color: #1e40af;
        }}
        .signature-box {{
            margin-top: 24px;
            display: flex;
            justify-content: space-between;
            font-size: 9.5px;
            color: #475569;
            padding-top: 4px;
        }}
        .btn-imprimir {{
            background: #1d4ed8;
            color: white;
            border: none;
            padding: 7px 16px;
            font-size: 11px;
            font-weight: 600;
            border-radius: 5px;
            cursor: pointer;
            margin-bottom: 8px;
            box-shadow: 0 2px 6px rgba(29, 78, 216, 0.3);
            transition: all 0.15s ease;
        }}
        .btn-imprimir:hover {{
            background: #1e40af;
            box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.35);
        }}
        @media print {{
            .btn-imprimir {{
                display: none !important;
            }}
            body {{
                padding: 0;
            }}
            @page {{
                margin: 6mm;
            }}
        }}
    </style>
</head>
<body>
    <button class="btn-imprimir" onclick="window.print()">🖨️ Imprimir Folha Econômica</button>

    <div class="header-box">
        <div class="header-title">FOLHA DE CONFERÊNCIA FÍSICA (CONTAGEM CEGA)</div>
        <div class="header-meta">
            <div>REMESSA: <strong>{remessa_selecionada}</strong></div>
            <div>LOCAL: <strong>{local_cad}</strong></div>
            <div>DATA: <strong>{data_cad}</strong></div>
        </div>
    </div>

    <table>
        <thead>
            <tr>
                <th style="width: 18%;">CÓDIGO</th>
                <th style="width: 62%;">DESCRIÇÃO DO PRODUTO</th>
                <th style="width: 20%; text-align: center;">QTD. CONFERIDA</th>
            </tr>
        </thead>
        <tbody>
            {linhas_tabela}
        </tbody>
    </table>

    <div class="signature-box">
        <div>Assinatura do Conferente: _____________________________________</div>
        <div>Data da Conferência: ____/____/________</div>
    </div>
</body>
</html>"""

                altura_calculada = max(360, 100 + (len(dados_remessa) * 26))
                components.html(documento_html, height=altura_calculada, scrolling=True)

# ==============================================================================
# OPÇÃO: DIGITAR CONFERÊNCIA CEGA & EXCLUSÃO DIRETA DA REMESSA
# ==============================================================================
elif menu == "Digitar Conferência Cega":
    st.markdown('<div class="main-title">🔍 Digitação de Conferência Cega e Validação</div>', unsafe_allow_html=True)

    with st.spinner("Buscando registros..."):
        df = carregar_dados_planilha()

    if df.empty:
        st.info("Nenhuma remessa encontrada para conferência.")
    else:
        remessas = [
            str(r).strip() for r in df["remessa"].dropna().unique().tolist()
            if str(r).strip() not in ["", "nan", "None"]
        ]

        if "mostrar_confirmacao_excluir" not in st.session_state:
            st.session_state.mostrar_confirmacao_excluir = False

        col_pesquisa, col_btn_del = st.columns([3.5, 1.5], vertical_alignment="bottom")

        with col_pesquisa:
            remessa_pesquisa = st.selectbox(
                "Pesquisar pelo Número da Remessa:",
                [""] + remessas,
                key="sel_remessa_conferencia"
            )

        with col_btn_del:
            if remessa_pesquisa:
                st.markdown('<div class="danger-btn">', unsafe_allow_html=True)
                if st.button("🗑️ Excluir Remessa", key="btn_abrir_excluir", use_container_width=True):
                    st.session_state.mostrar_confirmacao_excluir = not st.session_state.mostrar_confirmacao_excluir
                st.markdown('</div>', unsafe_allow_html=True)

        if remessa_pesquisa and st.session_state.mostrar_confirmacao_excluir:
            remessa_alvo_del = str(remessa_pesquisa).strip()
            total_linhas_del = len(df[df["remessa"].astype(str).str.strip() == remessa_alvo_del])

            st.markdown(f"""
            <div class="danger-box">
                <strong style="color: #991b1b; font-size: 12px;">⚠️ EXCLUIR TODA A REMESSA {remessa_alvo_del}</strong><br>
                <span style="color: #7f1d1d;">
                    Esta ação apagará <strong>todos os {total_linhas_del} itens</strong> desta remessa permanentemente da aba <strong>Conferencia</strong>.
                </span>
            </div>
            """, unsafe_allow_html=True)

            c_conf, c_btn1, c_btn2 = st.columns([2.5, 1.2, 1], vertical_alignment="center")
            with c_conf:
                chk_autoriza = st.checkbox(f"Confirmar exclusão definitiva da remessa {remessa_alvo_del}", key="chk_del_def")
            with c_btn1:
                st.markdown('<div class="danger-btn">', unsafe_allow_html=True)
                if st.button("Confirmar Exclusão", key="btn_confirmar_del_final", use_container_width=True):
                    if not chk_autoriza:
                        st.error("Marque a caixa de confirmação primeiro.")
                    else:
                        with st.spinner(f"Excluindo remessa {remessa_alvo_del}..."):
                            res_del = enviar_exclusao_remessa(remessa_alvo_del)
                            if res_del.get("status") == "success":
                                st.session_state.mostrar_confirmacao_excluir = False
                                carregar_dados_planilha_cached.clear()
                                st.success(f"✅ Remessa {remessa_alvo_del} excluída com sucesso!")
                                st.rerun()
                            else:
                                st.error(f"Erro: {res_del.get('message', 'Falha na API')}")
                st.markdown('</div>', unsafe_allow_html=True)
            with c_btn2:
                if st.button("Cancelar", key="btn_cancela_del", use_container_width=True):
                    st.session_state.mostrar_confirmacao_excluir = False
                    st.rerun()

        if remessa_pesquisa:
            remessa_alvo = str(remessa_pesquisa).strip()
            itens_remessa = df[df["remessa"].astype(str).str.strip() == remessa_alvo].copy()

            if itens_remessa.empty:
                st.warning("Nenhum item localizado para a remessa selecionada.")
            else:
                local_atual = str(itens_remessa["local"].iloc[0]).upper()
                data_atual_br = formatar_data_br(itens_remessa["data_importacao"].iloc[0])

                itens_remessa["quantidade"] = pd.to_numeric(itens_remessa["quantidade"], errors="coerce").fillna(0.0)
                itens_remessa["conferencia"] = pd.to_numeric(itens_remessa["conferencia"], errors="coerce")
                itens_remessa["divergencia"] = pd.to_numeric(itens_remessa["divergencia"], errors="coerce")

                ja_conferida = itens_remessa["conferencia"].notna().any()
                itens_divergentes = itens_remessa[itens_remessa["divergencia"].fillna(1) != 0].copy()

                if ja_conferida and len(itens_divergentes) > 0:
                    modo_reconferencia = True
                    dados_trabalho = itens_divergentes.copy()
                    st.warning(f"⚠️ **Segunda Conferência (Apenas Divergências):** Foram identificados **{len(itens_divergentes)} item(ns)** divergentes. Reconte apenas os itens listados abaixo.")
                elif ja_conferida and len(itens_divergentes) == 0:
                    modo_reconferencia = False
                    dados_trabalho = itens_remessa.copy()
                    st.success("✨ **Remessa 100% Conferida e Sem Divergências!** Todos os itens foram validados com sucesso.")
                else:
                    modo_reconferencia = False
                    dados_trabalho = itens_remessa.copy()
                    st.info("📋 **Primeira Conferência (Contagem Cega):** Digite a quantidade física contada para cada produto.")

                st.markdown(f"""
                <div class="metric-container">
                    <div class="metric-card" style="border-top: 3px solid #1d4ed8;">
                        <span>Remessa</span>
                        <strong>{remessa_alvo}</strong>
                    </div>
                    <div class="metric-card" style="border-top: 3px solid #64748b;">
                        <span>Local / Depósito</span>
                        <strong>{local_atual}</strong>
                    </div>
                    <div class="metric-card" style="border-top: 3px solid #64748b;">
                        <span>Data de Importação</span>
                        <strong>{data_atual_br}</strong>
                    </div>
                    <div class="metric-card" style="border-top: 3px solid #0f172a;">
                        <span>Itens a Conferir</span>
                        <strong>{len(dados_trabalho)}</strong>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                lista_conferentes = carregar_lista_conferentes()
                conferente_anterior = ""
                if "conferente" in dados_trabalho.columns and dados_trabalho["conferente"].dropna().any():
                    conferente_anterior = str(dados_trabalho["conferente"].dropna().iloc[0]).strip().upper()

                if not lista_conferentes:
                    st.warning("⚠️ Nenhum conferente localizado na coluna D da aba 'Local-Estoque'.")
                    nome_conferente_final = ""
                else:
                    idx_default = 0
                    if conferente_anterior in lista_conferentes:
                        idx_default = lista_conferentes.index(conferente_anterior) + 1
                    
                    nome_conferente_sel = st.selectbox(
                        "Selecione o Conferente Responsável *",
                        ["-- Selecione o conferente --"] + lista_conferentes,
                        index=idx_default
                    )
                    nome_conferente_final = "" if nome_conferente_sel == "-- Selecione o conferente --" else nome_conferente_sel

                dados_trabalho["conferencia"] = dados_trabalho["conferencia"].fillna(0.0)
                df_editavel = dados_trabalho[["row_index", "produto", "descricao", "conferencia"]].copy()

                st.markdown("""
                <div class="keyboard-hint">
                    <span style="font-size: 13px; color: #1d4ed8; font-weight: 800; line-height: 1;">⇊</span>
                    <span><strong>Agilidade de Digitação:</strong> Digite o valor e aperte <kbd>Enter</kbd> para salvar e descer direto para o próximo produto.</span>
                </div>
                """, unsafe_allow_html=True)

                injetar_atalho_teclado_tab()

                editado = st.data_editor(
                    df_editavel,
                    column_config={
                        "row_index": None,
                        "produto": st.column_config.TextColumn("Código", disabled=True),
                        "descricao": st.column_config.TextColumn("Descrição", disabled=True),
                        "conferencia": st.column_config.NumberColumn(
                            "Conferência (Físico)",
                            min_value=0.0,
                            step=1.0,
                            format="%.2f",
                            required=True
                        ),
                    },
                    use_container_width=True,
                    hide_index=True,
                    key=f"editor_conferencia_{remessa_alvo}_{modo_reconferencia}"
                )

                mapa_esperado = dados_trabalho.set_index("row_index")["quantidade"].to_dict()
                itens_com_divergencia_detectada = []

                for _, row in editado.iterrows():
                    r_id = int(row["row_index"])
                    conf_val = float(row["conferencia"])
                    qtd_esp = mapa_esperado.get(r_id, 0.0)
                    if conf_val - qtd_esp != 0:
                        itens_com_divergencia_detectada.append({
                            "row_index": r_id,
                            "produto": str(row["produto"]),
                            "descricao": str(row["descricao"]),
                            "conferido": conf_val,
                            "divergencia": conf_val - qtd_esp
                        })

                st.write("---")
                autorizar_divergencia = st.checkbox("⚠️ Autorizar encerramento/finalização da conferência com divergência")
                justificativas_itens = {}

                if autorizar_divergencia:
                    if len(itens_com_divergencia_detectada) == 0:
                        st.info("✨ Não há itens divergentes no momento. Ao salvar, todos os itens constarão como conferidos sem divergência.")
                    else:
                        st.markdown("""
                        <div class="divergence-box">
                            <strong style="color: #92400e;">📝 Justificativa Individual por Item Divergente</strong><br>
                            <span style="font-size: 11px; color: #78350f;">
                                Informe a justificativa específica para cada produto que apresentou divergência. Ela será gravada na linha exata do produto (Coluna J).
                            </span>
                        </div>
                        """, unsafe_allow_html=True)

                        for item_div in itens_com_divergencia_detectada:
                            r_id = item_div["row_index"]
                            label_item = f"Produto: {item_div['produto']} - {item_div['descricao']} (Qtd Físico: {item_div['conferido']:.2f})"
                            
                            obs_anterior = ""
                            if "observacao" in dados_trabalho.columns:
                                linha_orig = dados_trabalho[dados_trabalho["row_index"] == r_id]
                                if not linha_orig.empty and pd.notna(linha_orig["observacao"].iloc[0]):
                                    obs_anterior = str(linha_orig["observacao"].iloc[0]).strip()

                            justificativas_itens[r_id] = st.text_input(
                                f"Justificativa para {label_item} *",
                                value=obs_anterior,
                                placeholder="Ex: Mercadoria avariada / Sobra de lote / Falta confirmada no fornecedor",
                                key=f"justificativa_item_{r_id}"
                            )

                if st.button("⚖️ Comparar e Gravar", type="primary"):
                    if not nome_conferente_final:
                        st.error("⚠️ Selecione o **Nome do Conferente** na lista antes de gravar.")
                    else:
                        justificativas_pendentes = False
                        if autorizar_divergencia:
                            for it in itens_com_divergencia_detectada:
                                r_id = it["row_index"]
                                if not str(justificativas_itens.get(r_id, "")).strip():
                                    justificativas_pendentes = True
                                    break

                        if autorizar_divergencia and justificativas_pendentes:
                            st.error("⚠️ Você optou por autorizar a divergência. É **obrigatório** preencher a justificativa para todos os produtos divergentes listados acima.")
                        else:
                            with st.spinner("Gravando conferência na aba Conferencia..."):
                                itens_atualizar = []
                                resultados_exibicao = []

                                for _, row in editado.iterrows():
                                    r_id = int(row["row_index"])
                                    conf_val = float(row["conferencia"])
                                    qtd_esp = mapa_esperado.get(r_id, 0.0)
                                    div_val = conf_val - qtd_esp

                                    obs_do_item = ""
                                    if div_val != 0 and autorizar_divergencia:
                                        obs_do_item = str(justificativas_itens.get(r_id, "")).strip().upper()

                                    itens_atualizar.append({
                                        "row_index": r_id,
                                        "conferencia": conf_val,
                                        "divergencia": div_val,
                                        "conferente": nome_conferente_final,
                                        "observacao": obs_do_item
                                    })

                                    status = "Correto (Sem Divergência)" if div_val == 0 else "Divergente"
                                    resultados_exibicao.append({
                                        "produto": row["produto"],
                                        "descricao": row["descricao"],
                                        "conferencia": conf_val,
                                        "conferente": nome_conferente_final,
                                        "status": status,
                                        "justificativa": obs_do_item,
                                        "_tem_erro": (div_val != 0)
                                    })

                                res = enviar_atualizacao_conferencia(itens_atualizar)

                                if res.get("status") == "success":
                                    msg_sucesso = f"✅ Dados gravados com sucesso! Conferente: **{nome_conferente_final}**."
                                    if autorizar_divergencia and len(itens_com_divergencia_detectada) > 0:
                                        msg_sucesso += " Justificativas lançadas na linha de cada produto divergente (Coluna J)."
                                    st.success(msg_sucesso)
                                    
                                    df_resultado = pd.DataFrame(resultados_exibicao)
                                    
                                    def colorir_status(val):
                                        if "Divergente" in str(val):
                                            return "background-color: #fef2f2; color: #991b1b; font-weight: 700; border: 1px solid #fecaca;"
                                        else:
                                            return "background-color: #ecfdf5; color: #065f46; font-weight: 600; border: 1px solid #a7f3d0;"

                                    st.write("### 📊 Resultado da Conferência")
                                    
                                    colunas_tabela = ["produto", "descricao", "conferencia", "conferente", "status"]
                                    if autorizar_divergencia:
                                        colunas_tabela.append("justificativa")

                                    df_mostrar = df_resultado[colunas_tabela]
                                    styler_res = df_mostrar.style
                                    if hasattr(styler_res, "map"):
                                        styler_res = styler_res.map(colorir_status, subset=["status"])
                                    else:
                                        styler_res = styler_res.applymap(colorir_status, subset=["status"])

                                    st.dataframe(
                                        styler_res,
                                        column_config={
                                            "produto": "Código",
                                            "descricao": "Descrição",
                                            "conferencia": st.column_config.NumberColumn("Qtd. Conferida", format="%.2f"),
                                            "conferente": "Conferente",
                                            "status": "Situação da Contagem",
                                            "justificativa": "Justificativa (Coluna J)"
                                        },
                                        use_container_width=True
                                    )

                                    total_erros = df_resultado["_tem_erro"].sum()
                                    if total_erros == 0:
                                        st.balloons()
                                        st.success("🎉 **Perfeito!** Todos os itens batem com a remessa.")
                                    else:
                                        if autorizar_divergencia:
                                            st.info("ℹ️ **Conferência Finalizada com Justificativa:** As pendências foram autorizadas e registradas nos itens específicos.")
                                        else:
                                            st.warning(f"⚠️ **Atenção:** Existem **{total_erros} item(ns) divergente(s)**. Busque a remessa novamente para realizar a segunda conferência ou marque a opção de autorizar a divergência com justificativa item a item.")
                                else:
                                    mensagem_erro = res.get("message", "Falha na comunicação com a planilha")
                                    st.error(f"Erro ao salvar: {mensagem_erro}")

# ==============================================================================
# OPÇÃO: GESTÃO DE COMPRAS (CRUZAMENTO CONFERÊNCIA MÊS X ESTOQUE)
# ==============================================================================
elif menu == "Gestão de Compras":
    st.markdown('<div class="main-title">🛒 Gestão de Compras & Inteligência de Estoque</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Cruzamento dos produtos conferidos no mês com a posição de estoque atual para sugestão de compra, giro, cobertura, ruptura e estoque de segurança.</div>', unsafe_allow_html=True)

    with st.spinner("Carregando conferências e estoque..."):
        df_conf_raw = carregar_dados_planilha()
        df_estoque = carregar_estoque_cached()

    if df_estoque.empty:
        st.warning("⚠️ Não foi possível carregar a aba de Estoque (gid=593487989). Verifique se a planilha está acessível ou importe o Excel na aba **Contagem Cíclica**.")
    else:
        df_c = df_conf_raw.copy() if not df_conf_raw.empty else pd.DataFrame()
        if not df_c.empty:
            data_col = df_c["data_importacao"] if "data_importacao" in df_c.columns else pd.Series("", index=df_c.index, dtype=str)
            dt_parsed = pd.to_datetime(data_col, format="%d/%m/%Y", errors="coerce")
            dt_fallback = pd.to_datetime(data_col, errors="coerce", dayfirst=True)
            dt_final = pd.to_datetime(dt_parsed.fillna(dt_fallback).fillna(pd.Timestamp.now().normalize()), errors="coerce")

            df_c["dt_parsed"] = dt_final
            df_c["mes_ano"] = df_c["dt_parsed"].dt.strftime("%m/%Y")
            df_c["ano_mes_sort"] = df_c["dt_parsed"].dt.strftime("%Y-%m")
            df_c["conferencia"] = pd.to_numeric(df_c.get("conferencia", None), errors="coerce")
            df_c["divergencia"] = pd.to_numeric(df_c.get("divergencia", None), errors="coerce")
            df_c = df_c[df_c["conferencia"].notna()].copy()

        col_p1, col_p2, col_p3, col_p4 = st.columns([1.4, 1.0, 1.0, 1.2])
        with col_p1:
            if not df_c.empty:
                meses_disp = (
                    df_c[["ano_mes_sort", "mes_ano"]]
                    .drop_duplicates()
                    .sort_values("ano_mes_sort", ascending=False)["mes_ano"]
                    .tolist()
                )
            else:
                meses_disp = [datetime.now().strftime("%m/%Y")]
            mes_atual_str = datetime.now().strftime("%m/%Y")
            idx_m = meses_disp.index(mes_atual_str) if mes_atual_str in meses_disp else 0
            mes_compra = st.selectbox("Mês de Referência (Saída/Conferência):", meses_disp, index=idx_m)

        with col_p2:
            lead_time_dias = st.number_input("Lead Time (dias):", min_value=1, max_value=90, value=7, step=1)
        with col_p3:
            ciclo_compra_dias = st.number_input("Ciclo de Compra (dias):", min_value=1, max_value=90, value=30, step=1)
        with col_p4:
            fator_z = st.selectbox("Nível de Serviço (Fator Z):", [1.28, 1.65, 1.96, 2.33], index=1, help="1.28=90% | 1.65=95% | 1.96=97.5% | 2.33=99%")

        if not df_c.empty:
            df_c_mes = df_c[df_c["mes_ano"] == mes_compra].copy()
            df_diario = df_c_mes.groupby(["produto", "dt_parsed"], as_index=False)["conferencia"].sum()
            df_std = df_diario.groupby("produto")["conferencia"].std().fillna(0.0).reset_index()
            df_std.columns = ["produto", "desvio_diario"]

            df_consumo = df_c_mes.groupby("produto", as_index=False).agg(
                consumo_mes=("conferencia", "sum"),
                ocorrencias_conf=("produto", "count"),
                rupturas_div=("divergencia", lambda s: (s < 0).sum())
            )
            df_consumo = df_consumo.merge(df_std, on="produto", how="left")
            df_consumo["desvio_diario"] = df_consumo["desvio_diario"].fillna(0.0)
        else:
            df_consumo = pd.DataFrame(columns=["produto", "consumo_mes", "ocorrencias_conf", "rupturas_div", "desvio_diario"])

        df_base = df_estoque.merge(df_consumo, on="produto", how="left")
        for col_z in ["consumo_mes", "ocorrencias_conf", "rupturas_div", "desvio_diario"]:
            df_base[col_z] = df_base[col_z].fillna(0.0)

        dias_base_mes = 30.0
        df_base["consumo_diario"] = df_base["consumo_mes"] / dias_base_mes

        df_base["estoque_seguranca"] = (fator_z * df_base["desvio_diario"] * math.sqrt(lead_time_dias)).apply(lambda x: math.ceil(x) if x > 0 else 0)
        df_base["ponto_pedido"] = ((df_base["consumo_diario"] * lead_time_dias) + df_base["estoque_seguranca"]).apply(lambda x: math.ceil(x) if x > 0 else 0)

        df_base["cobertura_dias"] = np.where(
            df_base["consumo_diario"] > 0,
            (df_base["estoque_fisico"] / df_base["consumo_diario"]).round(1),
            np.nan
        )
        df_base["giro_estoque"] = np.where(
            df_base["estoque_fisico"] > 0,
            (df_base["consumo_mes"] / df_base["estoque_fisico"]).round(2),
            np.where(df_base["consumo_mes"] > 0, 99.9, 0.0)
        )
        df_base["taxa_ruptura_pct"] = np.where(
            df_base["ocorrencias_conf"] > 0,
            ((df_base["rupturas_div"] / df_base["ocorrencias_conf"]) * 100).round(1),
            0.0
        )

        demanda_ciclo = df_base["consumo_diario"] * ciclo_compra_dias
        necessidade = (demanda_ciclo + df_base["ponto_pedido"]) - df_base["estoque_fisico"]
        df_base["sugestao_compra"] = necessidade.apply(lambda x: math.ceil(x) if x > 0 else 0)

        def classificar_status_estoque(row):
            est = row["estoque_fisico"]
            pp = row["ponto_pedido"]
            cons = row["consumo_mes"]
            es = row["estoque_seguranca"]
            if est <= 0 and cons > 0:
                return "🔴 RUPTURA"
            elif est <= es and cons > 0:
                return "🔴 CRÍTICO"
            elif est <= pp and cons > 0:
                return "🟡 ATENÇÃO (REPOR)"
            elif cons == 0 and est > 0:
                return "⚪ LENTO / IMOBILIZADO"
            else:
                return "🟢 SAUDÁVEL"

        df_base["Status"] = df_base.apply(classificar_status_estoque, axis=1)

        qtd_criticos = len(df_base[df_base["Status"].str.contains("RUPTURA|CRÍTICO")])
        qtd_atencao = len(df_base[df_base["Status"].str.contains("ATENÇÃO")])
        itens_zerados = len(df_base[df_base["estoque_fisico"] <= 0])
        taxa_ruptura_geral = (itens_zerados / len(df_base) * 100) if len(df_base) > 0 else 0.0
        giro_medio = df_base[df_base["consumo_mes"] > 0]["giro_estoque"].replace(99.9, np.nan).mean()
        giro_medio = 0.0 if pd.isna(giro_medio) else giro_medio
        cob_media = df_base["cobertura_dias"].replace([np.inf, -np.inf], np.nan).mean()
        cob_media = 0.0 if pd.isna(cob_media) else cob_media

        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-card" style="border-top: 3px solid #dc2626;">
                <span>Críticos / Ruptura</span>
                <strong style="color: #dc2626;">{qtd_criticos} SKUs</strong>
            </div>
            <div class="metric-card" style="border-top: 3px solid #d97706;">
                <span>Atenção (Ponto Pedido)</span>
                <strong style="color: #d97706;">{qtd_atencao} SKUs</strong>
            </div>
            <div class="metric-card" style="border-top: 3px solid #1d4ed8;">
                <span>Giro Médio (Período)</span>
                <strong>{giro_medio:.2f}x</strong>
            </div>
            <div class="metric-card" style="border-top: 3px solid #059669;">
                <span>Cobertura Média</span>
                <strong>{cob_media:.1f} dias</strong>
            </div>
            <div class="metric-card" style="border-top: 3px solid #7c3aed;">
                <span>Taxa de Ruptura (Zerados)</span>
                <strong>{taxa_ruptura_geral:.1f}%</strong>
            </div>
        </div>
        """, unsafe_allow_html=True)

        col_fc1, col_fc2 = st.columns([2, 2])
        with col_fc1:
            grupos_est = ["TODOS"] + sorted(df_base["grupo"].unique().tolist())
            filtro_grupo_c = st.selectbox("Filtrar por Grupo:", grupos_est, key="filtro_grupo_compra")
        with col_fc2:
            status_opcoes = ["TODOS", "APENAS CRÍTICOS / RUPTURA / ATENÇÃO", "COM SUGESTÃO DE COMPRA", "LENTO / IMOBILIZADO"]
            filtro_status_c = st.selectbox("Filtrar por Situação:", status_opcoes, key="filtro_status_compra")

        df_exibir = df_base.copy()
        if filtro_grupo_c != "TODOS":
            df_exibir = df_exibir[df_exibir["grupo"] == filtro_grupo_c]
        if filtro_status_c == "APENAS CRÍTICOS / RUPTURA / ATENÇÃO":
            df_exibir = df_exibir[df_exibir["Status"].str.contains("RUPTURA|CRÍTICO|ATENÇÃO")]
        elif filtro_status_c == "COM SUGESTÃO DE COMPRA":
            df_exibir = df_exibir[df_exibir["sugestao_compra"] > 0]
        elif filtro_status_c == "LENTO / IMOBILIZADO":
            df_exibir = df_exibir[df_exibir["Status"].str.contains("LENTO")]

        df_exibir = df_exibir.sort_values(by=["sugestao_compra", "consumo_mes"], ascending=[False, False])

        colunas_compras = [
            "Status", "produto", "descricao", "grupo", "estoque_fisico",
            "consumo_mes", "consumo_diario", "giro_estoque", "cobertura_dias",
            "taxa_ruptura_pct", "estoque_seguranca", "ponto_pedido", "sugestao_compra"
        ]

        st.dataframe(
            df_exibir[colunas_compras],
            column_config={
                "Status": "Status",
                "produto": "Código",
                "descricao": "Descrição",
                "grupo": "Grupo",
                "estoque_fisico": st.column_config.NumberColumn("Estoque Atual", format="%.2f"),
                "consumo_mes": st.column_config.NumberColumn("Consumo Mês", format="%.2f"),
                "consumo_diario": st.column_config.NumberColumn("Média/Dia", format="%.2f"),
                "giro_estoque": st.column_config.NumberColumn("Giro", format="%.2fx"),
                "cobertura_dias": st.column_config.NumberColumn("Cobertura (dias)", format="%.1f"),
                "taxa_ruptura_pct": st.column_config.NumberColumn("Ruptura (%)", format="%.1f%%"),
                "estoque_seguranca": st.column_config.NumberColumn("Est. Segurança", format="%d"),
                "ponto_pedido": st.column_config.NumberColumn("Ponto Pedido", format="%d"),
                "sugestao_compra": st.column_config.NumberColumn("Sugestão Compra", format="%d"),
            },
            hide_index=True,
            use_container_width=True
        )

        csv_compras = df_exibir[colunas_compras].to_csv(index=False, sep=";").encode("utf-8-sig")
        st.download_button(
            label="📥 Exportar Sugestão de Compras (CSV)",
            data=csv_compras,
            file_name=f"sugestao_compras_{mes_compra.replace('/', '_')}.csv",
            mime="text/csv"
        )

# ==============================================================================
# OPÇÃO: CONTAGEM CÍCLICA (CRONOGRAMA 3 MESES + LANÇAMENTO + IMPORTAR ESTOQUE)
# ==============================================================================
elif menu == "Contagem Cíclica":
    st.markdown('<div class="main-title">🔁 Contagem Cíclica & Atualização de Estoque</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Planejamento diário (segunda a sexta em 3 meses), lançamento de contagens e importação do estoque atualizado.</div>', unsafe_allow_html=True)

    tab_cronograma, tab_lancar, tab_importar_est = st.tabs([
        "📅 Sugestão de Contagem Diária (3 meses)",
        "📝 Lançar Contagem Cíclica",
        "📤 Importar Estoque Atualizado (Excel)"
    ])

    df_estoque = carregar_estoque_cached()
    df_hist_cc = carregar_contagem_ciclica_cached()

    with tab_cronograma:
        if df_estoque.empty:
            st.warning("⚠️ Nenhum produto encontrado na aba de Estoque (gid=593487989). Utilize a aba 'Importar Estoque Atualizado' ao lado.")
        else:
            col_d1, col_d2 = st.columns([1.5, 2.5])
            with col_d1:
                data_inicio_ciclo = st.date_input("Data de Início do Ciclo (3 meses):", value=datetime.now().date(), key="dt_ini_ciclo")
            
            dt_ini_dt = datetime.combine(data_inicio_ciclo, datetime.min.time())
            codigos_contados_ciclo = extrair_codigos_contados_no_ciclo(df_hist_cc, dt_ini_dt)
            df_cronograma = gerar_cronograma_ciclico_3_meses(df_estoque, dt_ini_dt, codigos_contados_ciclo)

            if not df_cronograma.empty:
                dias_unicos_ciclo = sorted(
                    df_cronograma["Data Prevista"].unique().tolist(),
                    key=lambda x: datetime.strptime(x, "%d/%m/%Y")
                )
                hoje_str = datetime.now().strftime("%d/%m/%Y")
                idx_dia_hoje = dias_unicos_ciclo.index(hoje_str) if hoje_str in dias_unicos_ciclo else 0

                with col_d2:
                    dia_filtro_ciclo = st.selectbox(
                        "Visualizar Dia:",
                        ["TODOS OS DIAS (CICLO COMPLETO)"] + dias_unicos_ciclo,
                        index=idx_dia_hoje + 1 if hoje_str in dias_unicos_ciclo else 0
                    )

                qtd_contados = int((df_cronograma["Status Contagem"] == "✅ Contado").sum())
                qtd_pendentes = int((df_cronograma["Status Contagem"] == "⏳ Pendente").sum())

                st.markdown(f"""
                <div class="metric-container">
                    <div class="metric-card" style="border-top: 3px solid #1d4ed8;">
                        <span>Total de Produtos</span>
                        <strong>{len(df_cronograma)}</strong>
                    </div>
                    <div class="metric-card" style="border-top: 3px solid #059669;">
                        <span>Já Contados</span>
                        <strong style="color: #059669;">{qtd_contados}</strong>
                    </div>
                    <div class="metric-card" style="border-top: 3px solid #d97706;">
                        <span>Pendentes (Na Fila)</span>
                        <strong style="color: #d97706;">{qtd_pendentes}</strong>
                    </div>
                    <div class="metric-card" style="border-top: 3px solid #64748b;">
                        <span>Média Diária (Pendentes)</span>
                        <strong>{math.ceil(qtd_pendentes / max(1, len(dias_unicos_ciclo)))} itens/dia</strong>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                df_ciclo_show = df_cronograma if dia_filtro_ciclo == "TODOS OS DIAS (CICLO COMPLETO)" else df_cronograma[df_cronograma["Data Prevista"] == dia_filtro_ciclo]

                st.dataframe(
                    df_ciclo_show[["Data Prevista", "Dia da Semana", "Status Contagem", "produto", "descricao", "grupo", "estoque_fisico", "saida_em_processo", "estoque_real"]],
                    column_config={
                        "Data Prevista": "Data",
                        "Dia da Semana": "Dia",
                        "Status Contagem": "Status",
                        "produto": "Produto",
                        "descricao": "Descrição",
                        "grupo": "Grupo",
                        "estoque_fisico": st.column_config.NumberColumn("Estoque Físico", format="%.2f"),
                        "saida_em_processo": st.column_config.NumberColumn("Saída em Processo", format="%.2f"),
                        "estoque_real": st.column_config.NumberColumn("Estoque Real", format="%.2f"),
                    },
                    hide_index=True,
                    use_container_width=True
                )

                df_para_imprimir = df_ciclo_show[df_ciclo_show["Status Contagem"] == "⏳ Pendente"].copy()
                if df_para_imprimir.empty:
                    df_para_imprimir = df_ciclo_show.copy()

                titulo_imp = f"CONTAGEM CÍCLICA (3 MESES) - {dia_filtro_ciclo}"
                linhas_cc_html = ""
                for _, row in df_para_imprimir.iterrows():
                    linhas_cc_html += (
                        "<tr>"
                        f"<td style='border: 1px solid #94a3b8; padding: 4px 6px; font-size: 9.5px;'>{row['Data Prevista']}</td>"
                        f"<td style='border: 1px solid #94a3b8; padding: 4px 6px; font-weight: 700; font-size: 9.5px;'>{row['produto']}</td>"
                        f"<td style='border: 1px solid #94a3b8; padding: 4px 6px; font-size: 9.5px;'>{row['descricao']}</td>"
                        f"<td style='border: 1px solid #94a3b8; padding: 4px 6px; font-size: 9.5px;'>{row['grupo']}</td>"
                        "<td style='border: 1px solid #94a3b8; padding: 4px 6px; height: 22px;'></td>"
                        "</tr>"
                    )

                html_imp_cc = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            color: #0f172a;
            margin: 0;
            padding: 4px;
            background: #ffffff;
        }}
        .header-box {{
            border-bottom: 2px solid #1d4ed8;
            padding-bottom: 6px;
            margin-bottom: 8px;
        }}
        .header-title {{
            font-size: 13px;
            font-weight: 800;
            color: #1d4ed8;
            text-transform: uppercase;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 6px;
        }}
        th {{
            border: 1px solid #1d4ed8;
            background-color: #eff6ff;
            padding: 5px 6px;
            font-size: 10px;
            text-align: left;
            color: #1e40af;
        }}
        .signature-box {{
            margin-top: 24px;
            display: flex;
            justify-content: space-between;
            font-size: 9.5px;
            color: #475569;
        }}
        .btn-imprimir {{
            background: #1d4ed8;
            color: white;
            border: none;
            padding: 8px 18px;
            font-size: 11.5px;
            font-weight: 700;
            border-radius: 6px;
            cursor: pointer;
            margin-bottom: 10px;
            box-shadow: 0 2px 6px rgba(29, 78, 216, 0.3);
        }}
        .btn-imprimir:hover {{
            background: #1e40af;
        }}
        @media print {{
            .btn-imprimir {{ display: none !important; }}
            body {{ padding: 0; }}
            @page {{ margin: 6mm; }}
        }}
    </style>
</head>
<body>
    <button class="btn-imprimir" onclick="window.print()">🖨️ Imprimir Lista de Contagem Diária (Sem Estoque Físico)</button>
    <div class="header-box">
        <div class="header-title">{titulo_imp}</div>
        <div style="font-size: 10px; color: #475569;">Total de itens pendentes: <strong>{len(df_para_imprimir)}</strong> &nbsp;|&nbsp; Folha cega (sem saldo de estoque)</div>
    </div>
    <table>
        <thead>
            <tr>
                <th style="width: 12%;">DATA</th>
                <th style="width: 14%;">PRODUTO</th>
                <th style="width: 40%;">DESCRIÇÃO</th>
                <th style="width: 16%;">GRUPO</th>
                <th style="width: 18%; text-align: center;">CONTAGEM</th>
            </tr>
        </thead>
        <tbody>
            {linhas_cc_html}
        </tbody>
    </table>
    <div class="signature-box">
        <div>Assinatura do Conferente: _____________________________________</div>
        <div>Data da Contagem: ____/____/________</div>
    </div>
</body>
</html>"""
                st.write("---")
                altura_cc = max(320, 120 + (len(df_para_imprimir) * 26))
                components.html(html_imp_cc, height=altura_cc, scrolling=True)

    with tab_lancar:
        st.markdown("##### 📝 Registrar Contagem Cíclica")
        if df_estoque.empty:
            st.warning("⚠️ Lista de produtos em estoque indisponível. Importe a planilha de estoque primeiro.")
        else:
            df_est_unico = (
                df_estoque.drop_duplicates(subset=["produto"], keep="last")
                .sort_values(by=["produto"])
                .reset_index(drop=True)
            )
            lista_conferentes = carregar_lista_conferentes()
            codigos_produtos = df_est_unico["produto"].tolist()

            mapa_estoque = {}
            for _, r_est in df_est_unico.iterrows():
                k = _chave_produto(r_est["produto"])
                mapa_estoque[k] = {
                    "descricao": str(r_est["descricao"]).strip(),
                    "grupo": str(r_est["grupo"]).strip(),
                    "estoque_fisico": float(_normalizar_numero_br(pd.Series([r_est["estoque_fisico"]])).iloc[0]),
                    "saida_em_processo": float(_normalizar_numero_br(pd.Series([r_est["saida_em_processo"]])).iloc[0]),
                    "estoque_real": float(_normalizar_numero_br(pd.Series([r_est["estoque_real"]])).iloc[0]),
                }

            col_f1, col_f2, col_f3 = st.columns(3)
            with col_f1:
                cc_data = st.date_input("Data da Contagem *", value=datetime.now().date(), key="cc_data")
            with col_f2:
                if lista_conferentes:
                    cc_conferente = st.selectbox("Conferente *", ["-- Selecione --"] + lista_conferentes, key="cc_conferente")
                else:
                    cc_conferente = st.text_input("Conferente *", placeholder="Nome do conferente", key="cc_conferente_txt")
            with col_f3:
                cod_prod_sel = st.selectbox("Produto *", [""] + codigos_produtos, key="cc_prod_sel")

            chave_sel = _chave_produto(cod_prod_sel)
            info_prod = mapa_estoque.get(chave_sel, {
                "descricao": "",
                "grupo": "",
                "estoque_fisico": 0.0,
                "saida_em_processo": 0.0,
                "estoque_real": 0.0
            })
            estoque_fisico_val = float(info_prod["estoque_fisico"])
            saida_proc_val = float(info_prod["saida_em_processo"])
            estoque_real_val = float(info_prod["estoque_real"])

            col_v1, col_v2, col_v3, col_v4, col_v5 = st.columns([2.0, 1.0, 0.9, 1.0, 0.9])
            with col_v1:
                st.markdown('<div class="field-label-outside">Descrição</div>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="metric-card-compact"><strong>{info_prod["descricao"] or "-"}</strong></div>',
                    unsafe_allow_html=True,
                )
            with col_v2:
                st.markdown('<div class="field-label-outside">Grupo</div>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="metric-card-compact"><strong>{info_prod["grupo"] or "-"}</strong></div>',
                    unsafe_allow_html=True,
                )
            with col_v3:
                st.markdown('<div class="field-label-outside">Estoque Físico</div>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="metric-card-compact"><strong>{estoque_fisico_val:,.2f}</strong></div>',
                    unsafe_allow_html=True,
                )
            with col_v4:
                st.markdown('<div class="field-label-outside">Saída em Processo</div>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="metric-card-compact"><strong>{saida_proc_val:,.2f}</strong></div>',
                    unsafe_allow_html=True,
                )
            with col_v5:
                st.markdown('<div class="field-label-outside">Estoque Real</div>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="metric-card-compact"><strong>{estoque_real_val:,.2f}</strong></div>',
                    unsafe_allow_html=True,
                )

            col_c1, col_c2, col_c3 = st.columns(3)
            with col_c1:
                cc_contagem = st.number_input("Contagem *", min_value=0.0, value=0.0, step=1.0, format="%.2f", key="cc_contagem")
            with col_c2:
                cc_diferenca = float(cc_contagem) - estoque_fisico_val
                st.markdown('<div class="field-label-outside">Diferença (Contagem - Estoque)</div>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="metric-card-compact"><strong>{cc_diferenca:,.2f}</strong></div>',
                    unsafe_allow_html=True,
                )
            with col_c3:
                cc_acerto = st.selectbox("Feito Acerto? *", ["Não", "Sim"], key="cc_acerto")

            if st.button("💾 Gravar Contagem Cíclica", type="primary", key="btn_gravar_cc"):
                conf_final = "" if cc_conferente == "-- Selecione --" else str(cc_conferente).strip().upper()
                if not cod_prod_sel:
                    st.error("Selecione um produto para gravar a contagem.")
                elif not conf_final:
                    st.error("Informe/selecione o conferente.")
                else:
                    registro_cc = {
                        "data_contagem": cc_data.strftime("%d/%m/%Y"),
                        "conferente": conf_final,
                        "produto": cod_prod_sel,
                        "descricao": info_prod["descricao"],
                        "grupo": info_prod["grupo"],
                        "estoque_fisico": estoque_fisico_val,
                        "saida_em_processo": saida_proc_val,
                        "estoque_real": estoque_real_val,
                        "contagem": float(cc_contagem),
                        "diferenca": cc_diferenca,
                        "feito_acerto": cc_acerto
                    }
                    with st.spinner("Gravando contagem cíclica..."):
                        res_cc = enviar_contagem_ciclica(registro_cc)
                        if res_cc.get("status") == "success":
                            st.success(f"✅ Contagem do produto **{cod_prod_sel}** gravada com sucesso! Diferença: **{cc_diferenca:.2f}**.")
                        else:
                            st.error(f"Erro ao gravar na aba '{ABA_CONTAGEM_CICLICA}' (gid={GID_CONTAGEM_CICLICA}): {res_cc.get('message', 'Verifique se a ação registrar_contagem_ciclica está implementada no Apps Script.')}")

        st.write("---")
        st.markdown("##### 📋 Histórico de Contagens Cíclicas")
        if not df_hist_cc.empty:
            st.dataframe(df_hist_cc, hide_index=True, use_container_width=True)
        else:
            st.info(f"Nenhum lançamento encontrado na aba '{ABA_CONTAGEM_CICLICA}' até o momento.")

    with tab_importar_est:
        st.markdown("##### 📤 Importar Planilha Excel de Estoque Atualizado")
        st.markdown(
            f'<div class="sub-title">Os dados serão enviados para a aba de Estoque (<strong>gid={GID_ESTOQUE}</strong>). '
            f'Filtro ativo: apenas grupos <strong>1 INSUMOS</strong>, <strong>3 SNACKS</strong> e <strong>6 DESCARTAVEIS</strong>.</div>',
            unsafe_allow_html=True,
        )

        if "uploader_estoque_key" not in st.session_state:
            st.session_state.uploader_estoque_key = 0
        if "importacao_estoque_sucesso" not in st.session_state:
            st.session_state.importacao_estoque_sucesso = False
        if "importacao_estoque_msg" not in st.session_state:
            st.session_state.importacao_estoque_msg = ""

        if st.session_state.importacao_estoque_sucesso:
            st.success(st.session_state.importacao_estoque_msg)
            if st.button("OK", type="primary", key="btn_ok_limpar_estoque"):
                st.session_state.importacao_estoque_sucesso = False
                st.session_state.importacao_estoque_msg = ""
                st.session_state.uploader_estoque_key += 1
                st.rerun()
        else:
            arquivo_est = st.file_uploader(
                "Selecione o arquivo Excel de Estoque Atualizado",
                type=["xlsx", "xls"],
                key=f"uploader_estoque_{st.session_state.uploader_estoque_key}",
            )
            if arquivo_est is not None:
                itens_est, total_lidos_est, total_ign_est = extrair_excel_estoque(arquivo_est)
                if not itens_est:
                    st.warning(
                        f"Nenhum produto dos grupos permitidos (1 INSUMOS, 3 SNACKS, 6 DESCARTAVEIS) encontrado ou arquivo inválido/ilegível. "
                        f"Total lidos: {total_lidos_est} | Ignorados: {total_ign_est}."
                    )
                else:
                    st.info(
                        f"🔎 **{len(itens_est)} produto(s)** importáveis (de {total_lidos_est} lidos; "
                        f"**{total_ign_est}** ignorados por grupo). Confira a prévia abaixo:"
                    )
                    df_prev_est = pd.DataFrame(itens_est)
                    st.dataframe(df_prev_est.head(50), hide_index=True, use_container_width=True)

                    if st.button("🚀 Atualizar Aba de Estoque", type="primary", key="btn_atualizar_est"):
                        linhas_est = [
                            [
                                i["Produto"],
                                i["Descricao"],
                                i["Grupo"],
                                i["Un"],
                                float(i["Estoque_Fisico"]),
                                float(i["Saida_em_Processo"]),
                                float(i["Entrada_em_Processo"]),
                                float(i["Estoque_Real"]),
                                float(i["Saida_Reservada"]),
                                float(i["Saida_Nao_Baixa_Estoque"]),
                                float(i["Em_Inventario"]),
                            ]
                            for i in itens_est
                        ]
                        with st.spinner("Enviando estoque atualizado para a planilha..."):
                            res_est = enviar_importacao_estoque(linhas_est)
                            if res_est.get("status") == "success":
                                st.session_state.importacao_estoque_msg = (
                                    f"✅ Estoque importado com sucesso! **{len(linhas_est)}** itens enviados para a aba `gid={GID_ESTOQUE}` "
                                    f"({total_ign_est} ignorados fora dos grupos permitidos)."
                                )
                                st.session_state.importacao_estoque_sucesso = True
                                st.rerun()
                            else:
                                st.error(f"Erro ao atualizar estoque: {res_est.get('message', 'Verifique se a ação importar_estoque está implementada no Apps Script.')}")

# ==============================================================================
# OPÇÃO: CADASTRAR NOVO CONFERENTE (Aba Local-Estoque - Coluna D)
# ==============================================================================
elif menu == "Cadastrar Novo Conferente":
    st.markdown('<div class="main-title">👤 Cadastro de Conferente</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Os conferentes são lidos e gravados na Coluna D da aba <strong>Local-Estoque</strong>.</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([2, 1])
    with col1:
        novo_conferente = st.text_input("Nome Completo do Conferente *", placeholder="Ex: JOÃO SILVA")
        if st.button("Cadastrar Conferente", type="primary"):
            if not novo_conferente.strip():
                st.error("Informe o nome do conferente para realizar o cadastro.")
            else:
                nome_formatado = novo_conferente.strip().upper()
                with st.spinner("Salvando novo conferente..."):
                    res = enviar_cadastro_conferente(nome_formatado)
                    if res.get("status") == "success":
                        st.success(f"✅ Conferente **{nome_formatado}** cadastrado com sucesso!")
                        st.balloons()
                    else:
                        mensagem_erro = res.get("message", "Falha de comunicação")
                        st.error(f"Erro ao cadastrar: {mensagem_erro}")

    st.write("---")
    st.write("#### 👥 Conferentes Atualmente Cadastrados:")
    conferentes_atuais = carregar_lista_conferentes()
    if conferentes_atuais:
        df_conf = pd.DataFrame(conferentes_atuais, columns=["Nome do Conferente"])
        st.dataframe(df_conf, use_container_width=True)
    else:
        st.info("Nenhum conferente localizado até o momento.")