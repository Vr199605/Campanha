import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go

# ---------------------------
# Estilo & Configuração
# ---------------------------
st.set_page_config(page_title="Assistente Inteligente de Consórcio", layout="wide", initial_sidebar_state="expanded")

# CSS minimalista
st.markdown(
    """
    <style>
    .stApp { background-color: #F7F7F8; color: #0B1220; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial; }
    .big-number { font-size: 42px; font-weight: 700; }
    .muted { color: #6B7280; }
    .card { background: #FFFFFF; border-radius: 10px; padding: 18px; box-shadow: 0 6px 18px rgba(15,15,15,0.06); }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------
# Header
# ---------------------------
st.title("🔮 Assistente Inteligente de Consórcio")
st.markdown("Simule, compare e apresente estratégias com visual premium e precisão técnica.")

st.markdown("---")

# ---------------------------
# Inputs (sidebar)
# ---------------------------
st.sidebar.header("Dados da Simulação")

# Valores principais
carta_valor = st.sidebar.number_input("Valor da carta (R$)", min_value=1_000.0, value=120_000.0, step=1000.0, format="%.2f")
prazo_meses = st.sidebar.slider("Prazo (meses)", min_value=12, max_value=240, value=120, step=1)

# Taxas do consórcio
taxa_admin_pct = st.sidebar.number_input("Taxa de administração (%)", min_value=0.0, value=18.0, step=0.1, format="%.2f") / 100.0
fundo_reserva_pct = st.sidebar.number_input("Fundo de reserva (%)", min_value=0.0, value=2.0, step=0.1, format="%.2f") / 100.0
redutor_pct = st.sidebar.number_input("Redutor (%)", min_value=0.0, value=0.0, step=0.1, format="%.2f") / 100.0

# Lance opcional
st.sidebar.markdown("*Lance inicial (opcional)*")
lance_mode = st.sidebar.selectbox("Tipo de lance", ["Nenhum", "Valor (R$)", "Percentual (%)"])
if lance_mode == "Valor (R$)":
    lance_value = st.sidebar.number_input("Lance (R$)", min_value=0.0, value=0.0, step=100.0, format="%.2f")
elif lance_mode == "Percentual (%)":
    lance_pct = st.sidebar.number_input("Lance (%)", min_value=0.0, value=10.0, step=0.1, format="%.2f") / 100.0
    lance_value = lance_pct * carta_valor
else:
    lance_value = 0.0

# Comparação
st.sidebar.markdown("---")
st.sidebar.header("Comparar com")
fin_annual_rate_pct = st.sidebar.number_input("Taxa anual financiamento (%)", min_value=0.0, value=12.0, step=0.1, format="%.2f") / 100.0
he_annual_rate_pct = st.sidebar.number_input("Taxa anual Home Equity (juros simples)", min_value=0.0, value=8.0, step=0.1, format="%.2f") / 100.0
he_term_years = st.sidebar.number_input("Prazo Home Equity (anos)", min_value=1, max_value=30, value=5)

# Cenários múltiplos
st.sidebar.markdown("---")
st.sidebar.subheader("Cenários de lance (probabilidade)")
media_lance_20 = st.sidebar.number_input("Lance médio 20% chance (%)", min_value=0.0, value=20.0, step=0.5) / 100.0
media_lance_50 = st.sidebar.number_input("Lance médio 50% chance (%)", min_value=0.0, value=35.0, step=0.5) / 100.0
media_lance_80 = st.sidebar.number_input("Lance médio 80% chance (%)", min_value=0.0, value=50.0, step=0.5) / 100.0

# Botão
if st.sidebar.button("Rodar Simulação"):
    run_sim = True
else:
    run_sim = False

# ---------------------------
# Funções
# ---------------------------
def calc_consorcio(P, admin_pct, fundo_pct, redutor_pct, lance_upfront, n_months):
    admin_value = admin_pct * P
    fundo_value = fundo_pct * P
    redutor_value = redutor_pct * P
    total_cost = P + admin_value + fundo_value - redutor_value
    mensalidade = max((total_cost - lance_upfront) / n_months, 0.0)
    return total_cost, mensalidade

def calc_financiamento_price(P, annual_rate, n_months):
    r = annual_rate / 12.0
    if r == 0:
        mensal = P / n_months
    else:
        mensal = P * (r * (1 + r) * n_months) / ((1 + r) * n_months - 1)
    total_pago = mensal * n_months
    return total_pago, mensal, total_pago - P

def calc_home_equity(P, annual_rate, years):
    juros = P * annual_rate * years
    total_pago = P + juros
    n_months = years * 12
    return total_pago, total_pago / n_months, juros, n_months

# ---------------------------
# Execução
# ---------------------------
if run_sim:
    # Consórcio
    cons_total, cons_mensal = calc_consorcio(carta_valor, taxa_admin_pct, fundo_reserva_pct, redutor_pct, lance_value, prazo_meses)

    # Financiamento
    fin_total, fin_mensal, fin_juros = calc_financiamento_price(carta_valor, fin_annual_rate_pct, prazo_meses)

    # Home equity
    he_total, he_mensal, he_juros, he_meses = calc_home_equity(carta_valor, he_annual_rate_pct, he_term_years)

    # Tabela comparativa
    comparativo = pd.DataFrame([
        ["Consórcio (c/ lance)", cons_mensal, cons_total, cons_total - carta_valor, prazo_meses],
        ["Financiamento", fin_mensal, fin_total, fin_juros, prazo_meses],
        [f"Home Equity ({he_term_years} anos)", he_mensal, he_total, he_juros, he_meses]
    ], columns=["Produto", "Mensalidade (R$)", "Total Pago (R$)", "Taxas/Juros (R$)", "Prazo (meses)"])

    st.subheader("📊 Comparativo geral")
    st.dataframe(comparativo.style.format({
        "Mensalidade (R$)": "R$ {:,.2f}",
        "Total Pago (R$)": "R$ {:,.2f}",
        "Taxas/Juros (R$)": "R$ {:,.2f}"
    }))

    # Cenários múltiplos
    cenarios = [
        {"Chance": "20%", "Lance (%)": media_lance_20},
        {"Chance": "50%", "Lance (%)": media_lance_50},
        {"Chance": "80%", "Lance (%)": media_lance_80},
    ]
    dados_cenarios = []
    for cenario in cenarios:
        lance_valor = cenario["Lance (%)"] * carta_valor
        total_cost, mensalidade = calc_consorcio(carta_valor, taxa_admin_pct, fundo_reserva_pct, redutor_pct, lance_valor, prazo_meses)
        dados_cenarios.append({
            "Chance": cenario["Chance"],
            "Lance (%)": cenario["Lance (%)"] * 100,
            "Lance (R$)": lance_valor,
            "Mensalidade (R$)": mensalidade,
            "Total Pago (R$)": total_cost
        })

    df_cenarios = pd.DataFrame(dados_cenarios)
    st.subheader("🎯 Cenários de lance sugeridos")
    st.dataframe(df_cenarios.style.format({
        "Lance (%)": "{:,.1f}%",
        "Lance (R$)": "R$ {:,.2f}",
        "Mensalidade (R$)": "R$ {:,.2f}",
        "Total Pago (R$)": "R$ {:,.2f}"
    }))

    # Gráfico
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df_cenarios["Chance"],
        y=df_cenarios["Mensalidade (R$)"],
        text=[f"R$ {v:,.0f}" for v in df_cenarios["Mensalidade (R$)"]],
        textposition="auto"
    ))
    fig.update_layout(title="Impacto do Lance na Mensalidade", template="plotly_white")
    st.plotly_chart(fig, use_container_width=True)

    # Insights
    economia_vs_fin = fin_total - cons_total
    st.markdown(f"💡 *Economia do consórcio vs financiamento:* R$ {economia_vs_fin:,.2f}")

    # Exemplo de fala estilizado
    st.markdown(
        f"""
        <div style="
            background-color: #EAF4FF;
            border-left: 6px solid #2B6CB0;
            padding: 15px 20px;
            border-radius: 8px;
            font-size: 16px;
            line-height: 1.5;
        ">
            <strong>📢 Exemplo de fala:</strong><br>
            Com <strong>{media_lance_50*100:.1f}%</strong> de lance 
            (<strong>R$ {media_lance_50*carta_valor:,.2f}</strong>), 
            sua chance média de contemplar é <strong>50%</strong> 
            e a parcela cai para <strong>R$ {dados_cenarios[1]['Mensalidade (R$)']:,.2f}</strong>.
        </div>
        """,
        unsafe_allow_html=True
    )

else:
    st.markdown("Use a barra lateral para configurar e clique em *Rodar Simulação*.")
