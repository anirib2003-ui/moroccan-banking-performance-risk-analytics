import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
try:
    import pyodbc
except ImportError:
    pyodbc = None
import streamlit as st

st.set_page_config(
    page_title="Moroccan Banking Analytics 2025",
    page_icon="🏦",
    layout="wide",
)

# تحسين شكل الـ KPI Cards
st.markdown(
    """
    <style>
    div[data-testid="metric-container"] {
        background-color: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.12);
        padding: 15px 20px;
        border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

SERVER = r".\SQLEXPRESS"
DATABASE = "MoroccanBankingDB"
CSV_FALLBACK = "data/processed/moroccan_banks_2025_kpis.csv"


@st.cache_data(ttl=300)
def load_data():
    """Load data from SQL Server views, fallback to processed CSV if unreachable."""
    try:
        conn_str = (
            f"DRIVER={{ODBC Driver 17 for SQL Server}};"
            f"SERVER={SERVER};"
            f"DATABASE={DATABASE};"
            f"Trusted_Connection=yes;"
            f"TrustServerCertificate=yes;"
        )
        conn = pyodbc.connect(conn_str, timeout=3)
        df_sum = pd.read_sql("SELECT * FROM dbo.vw_bank_summary_2025", conn)
        df_risk = pd.read_sql("SELECT * FROM dbo.vw_bank_risk_and_solvency_2025", conn)
        conn.close()
        return df_sum, df_risk, "SQL Server (.\\SQLEXPRESS / MoroccanBankingDB)"
    except Exception:
        if os.path.exists(CSV_FALLBACK):
            df = pd.read_csv(CSV_FALLBACK)
            df["pnb_share_pct"] = (df["pnb"] / df["pnb"].sum() * 100).round(2)
            df["assets_share_pct"] = (
                df["total_assets"] / df["total_assets"].sum() * 100
            ).round(2)
            df["rank_by_pnb"] = df["pnb"].rank(ascending=False).astype(int)
            df["liquidity_profile"] = df["ldr_pct"].apply(
                lambda x: "Tension Liquidité (LDR > 100%)"
                if x > 100
                else ("Équilibré (90%-100%)" if x >= 90 else "Excédent Liquidité (LDR < 90%)")
            )
            return df, df, f"CSV Fallback ({CSV_FALLBACK})"
        st.error("Aucune source de données trouvée (SQL Server ou CSV)!")
        st.stop()


def _extreme_bank_insight(df, metric, label, *, highest):
    if "bank_name" not in df.columns or metric not in df.columns:
        return None

    values = df[["bank_name", metric]].copy()
    values[metric] = pd.to_numeric(values[metric], errors="coerce")
    values = values.dropna(subset=[metric])
    if values.empty:
        return None

    target = values[metric].max() if highest else values[metric].min()
    banks = values.loc[values[metric].eq(target), "bank_name"].astype(str).tolist()
    return f"{label} : {', '.join(banks)} ({target:.2f} %)."


def render_performance_insight(df_selected):
    insight = _extreme_bank_insight(
        df_selected, "roa_pct", "Meilleur ROA", highest=True
    )
    if insight:
        st.info(f"**Insight performance :** {insight}")
    else:
        st.caption(
            "Insight ROA indisponible : aucune valeur exploitable "
            "pour les banques sélectionnées."
        )


def render_risk_insights(df_selected):
    insight = _extreme_bank_insight(
        df_selected, "cost_of_risk_pct",
        "Coût du risque le plus bas",
        highest=False,
    )
    if insight:
        st.info(f"**Insight risque :** {insight}")
    else:
        st.caption(
            "Insight CoR indisponible : aucune valeur exploitable "
            "pour les banques sélectionnées."
        )

    if "bank_name" not in df_selected.columns or "ldr_pct" not in df_selected.columns:
        st.caption("Alerte LDR indisponible : colonne ldr_pct absente.")
        return

    ldr = df_selected[["bank_name", "ldr_pct"]].copy()
    ldr["ldr_pct"] = pd.to_numeric(ldr["ldr_pct"], errors="coerce")
    ldr = ldr.dropna(subset=["ldr_pct"])
    over_limit = ldr.loc[ldr["ldr_pct"] > 100]

    if over_limit.empty:
        if ldr.empty:
            st.caption(
                "Alerte LDR indisponible : aucune valeur exploitable "
                "pour les banques sélectionnées."
            )
        else:
            st.success("Aucune banque sélectionnée ne dépasse un LDR de 100 %.")
    else:
        details = ", ".join(
            f"{bank} ({value:.1f} %)"
            for bank, value in over_limit[
                ["bank_name", "ldr_pct"]
            ].itertuples(index=False, name=None)
        )
        st.warning(f"**Alerte LDR (> 100 %) :** {details}.")


df_summary, df_risk, source_label = load_data()

# Sidebar
st.sidebar.title("🏦 Banking Analytics")
st.sidebar.caption(f"**Source:** {source_label}")

page = st.sidebar.radio(
    "Navigation",
    ["Executive Performance", "Risk, Liquidity & Solvency"],
)

all_banks = sorted(df_summary["bank_name"].unique())
selected_banks = st.sidebar.multiselect(
    "Filtrer par banque",
    options=all_banks,
    default=all_banks,
)

df_s = df_summary[df_summary["bank_name"].isin(selected_banks)].copy()
df_r = df_risk[df_risk["bank_name"].isin(selected_banks)].copy()

if df_s.empty:
    st.warning("Veuillez sélectionner au moins une banque dans le filtre à gauche.")
    st.stop()

# دمج الجدولين للرسوم المشتركة
risk_cols = [
    "bank_name",
    "cost_of_risk_pct",
    "cost_of_risk_bps",
    "ldr_pct",
    "tier1_ratio_pct",
    "solvency_ratio_pct",
    "liquidity_profile",
]
available_risk_cols = [c for c in risk_cols if c in df_r.columns]
df_merged = pd.merge(
    df_s,
    df_r[available_risk_cols],
    on="bank_name",
    how="left",
    suffixes=("", "_r"),
)

# زر تحميل الداتا
csv_bytes = df_merged.to_csv(index=False).encode("utf-8-sig")
st.sidebar.divider()
st.sidebar.download_button(
    label="📥 Télécharger les données (CSV)",
    data=csv_bytes,
    file_name="moroccan_banks_2025_filtered.csv",
    mime="text/csv",
)

# =========================
# PAGE 1: EXECUTIVE OVERVIEW
# =========================
if page == "Executive Performance":
    st.title("📊 Moroccan Banking Performance Overview (2025)")
    st.markdown("**Scope:** Consolidated IFRS | **Unit:** Millions MAD (MDH)")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total PNB (MDH)", f"{df_s['pnb'].sum():,.1f}")
    c2.metric("Total RNPG (MDH)", f"{df_s['rnpg'].sum():,.1f}")
    c3.metric("Total Assets (MDH)", f"{df_s['total_assets'].sum():,.1f}")
    c4.metric("Avg Net Margin %", f"{df_s['net_margin_pct'].mean():.2f}%")

    st.divider()
    col_left, col_right = st.columns([1.4, 1])

    with col_left:
        st.subheader("PNB vs RNPG by Bank (MDH)")
        df_melt = df_s.melt(
            id_vars=["bank_name"],
            value_vars=["pnb", "rnpg"],
            var_name="Metric",
            value_name="MDH",
        )
        fig_bar = px.bar(
            df_melt,
            x="bank_name",
            y="MDH",
            color="Metric",
            barmode="group",
            text_auto=".0f",
            color_discrete_map={"pnb": "#2563EB", "rnpg": "#10B981"},
        )
        fig_bar.update_layout(xaxis_title="", yaxis_title="MDH", legend_title="")
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_right:
        st.subheader("Market Share (Total Assets)")
        fig_donut = px.pie(
            df_s,
            names="bank_name",
            values="total_assets",
            hole=0.55,
        )
        fig_donut.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(fig_donut, use_container_width=True)

    st.divider()
    col_eff, col_tbl = st.columns([1, 1.4])

    with col_eff:
        st.subheader("Cost-to-Income Ratio (%) — Lower is Better")
        df_ci = df_s.sort_values("cost_to_income_pct", ascending=True)
        avg_ci = df_s["cost_to_income_pct"].mean()
        fig_ci = px.bar(
            df_ci,
            x="cost_to_income_pct",
            y="bank_name",
            orientation="h",
            text_auto=".1f",
            color="cost_to_income_pct",
            color_continuous_scale="Tealgrn_r",
        )
        fig_ci.add_vline(
            x=avg_ci,
            line_dash="dash",
            line_color="#F59E0B",
            annotation_text=f"Moyenne: {avg_ci:.1f}%",
            annotation_position="top",
        )
        fig_ci.update_layout(xaxis_title="%", yaxis_title="", coloraxis_showscale=False)
        st.plotly_chart(fig_ci, use_container_width=True)

    with col_tbl:
        st.subheader("Ranking & Key Profitability Metrics")
        cols_show = [
            "rank_by_pnb",
            "bank_name",
            "pnb",
            "rbe",
            "rnpg",
            "cost_to_income_pct",
            "net_margin_pct",
            "roa_pct",
            "roe_pct",
        ]
        available_cols = [c for c in cols_show if c in df_s.columns]
        st.dataframe(
            df_s[available_cols].sort_values("rank_by_pnb"),
            use_container_width=True,
            hide_index=True,
        )

    render_performance_insight(df_s)

# ==================================
# PAGE 2: RISK, LIQUIDITY & SOLVENCY
# ==================================
else:
    st.title("🛡️ Risk, Liquidity & Solvency Analysis (2025)")
    st.markdown("**Scope:** Consolidated IFRS | **Focus:** Credit Risk, LDR & Capital Adequacy")

    c1, c2, c3 = st.columns(3)
    c1.metric("Avg Cost of Risk %", f"{df_r['cost_of_risk_pct'].mean():.2f}%")
    c2.metric("Avg LDR %", f"{df_r['ldr_pct'].mean():.2f}%")
    c3.metric("Avg Solvency Ratio %", f"{df_r['solvency_ratio_pct'].mean():.2f}%")

    st.divider()
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("Cost of Risk (bps) — Lower is Better")
        df_cor = df_r.sort_values("cost_of_risk_bps", ascending=True)
        fig_cor = px.bar(
            df_cor,
            x="cost_of_risk_bps",
            y="bank_name",
            orientation="h",
            text_auto=".0f",
            color="cost_of_risk_bps",
            color_continuous_scale="RdYlGn_r",
        )
        fig_cor.update_layout(xaxis_title="bps", yaxis_title="", coloraxis_showscale=False)
        st.plotly_chart(fig_cor, use_container_width=True)

    with col_right:
        st.subheader("Loan-to-Deposit Ratio (LDR %)")
        df_ldr = df_r.sort_values("ldr_pct", ascending=False)
        hover_cols = ["liquidity_profile"] if "liquidity_profile" in df_ldr.columns else None
        fig_ldr = px.bar(
            df_ldr,
            x="bank_name",
            y="ldr_pct",
            text_auto=".1f",
            color="ldr_pct",
            color_continuous_scale="Blues",
            hover_data=hover_cols,
        )
        fig_ldr.add_hline(
            y=100,
            line_dash="dash",
            line_color="red",
            annotation_text="100% Threshold",
            annotation_position="top right",
        )
        fig_ldr.update_layout(xaxis_title="", yaxis_title="LDR %", coloraxis_showscale=False)
        st.plotly_chart(fig_ldr, use_container_width=True)

    st.divider()
    col_scat, col_cap = st.columns([1.1, 1])

    with col_scat:
        st.subheader("Risk vs Return Matrix (Bubble = Total Assets)")
        fig_scat = px.scatter(
            df_merged,
            x="cost_of_risk_pct",
            y="net_margin_pct",
            size="total_assets",
            color="bank_name",
            text="bank_name",
            hover_data=["pnb", "rnpg", "ldr_pct"],
            size_max=55,
        )
        fig_scat.update_traces(textposition="top center")
        fig_scat.update_layout(
            xaxis_title="Cost of Risk (%)",
            yaxis_title="Net Margin (%)",
            showlegend=False,
        )
        st.plotly_chart(fig_scat, use_container_width=True)

    with col_cap:
        st.subheader("Capital Adequacy: Tier 1 vs Solvency Ratio (%)")
        fig_cap = go.Figure()
        fig_cap.add_trace(
            go.Bar(
                name="Tier 1 Ratio %",
                x=df_r["bank_name"],
                y=df_r["tier1_ratio_pct"],
                text=df_r["tier1_ratio_pct"],
                textposition="auto",
                marker_color="#38BDF8",
            )
        )
        fig_cap.add_trace(
            go.Bar(
                name="Solvency Ratio %",
                x=df_r["bank_name"],
                y=df_r["solvency_ratio_pct"],
                text=df_r["solvency_ratio_pct"],
                textposition="auto",
                marker_color="#1D4ED8",
            )
        )
        fig_cap.update_layout(barmode="group", yaxis_title="%", xaxis_title="")
        st.plotly_chart(fig_cap, use_container_width=True)

    st.subheader("Liquidity Profile & Risk Summary")
    liq_cols = [
        "bank_name",
        "ldr_pct",
        "liquidity_profile",
        "cost_of_risk_pct",
        "cost_of_risk_bps",
        "solvency_ratio_pct",
    ]
    available_liq_cols = [c for c in liq_cols if c in df_r.columns]
    st.dataframe(
        df_r[available_liq_cols].sort_values("cost_of_risk_pct"),
        use_container_width=True,
        hide_index=True,
    )

    render_risk_insights(df_r)