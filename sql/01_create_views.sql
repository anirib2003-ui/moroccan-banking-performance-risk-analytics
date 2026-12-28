USE MoroccanBankingDB;
GO

-- 1. View شاملة للأداء وحصة السوق
CREATE OR ALTER VIEW dbo.vw_bank_summary_2025 AS
SELECT
    bank_name,
    year,
    pnb,
    rbe,
    rnpg,
    total_assets,
    customer_loans,
    customer_deposits,
    cost_to_income_pct,
    net_margin_pct,
    roa_pct,
    roe_pct,
    -- حصة كل بنك من مجموع البنوك الخمسة (Market Share %)
    ROUND(pnb * 100.0 / SUM(pnb) OVER (), 2) AS pnb_share_pct,
    ROUND(rnpg * 100.0 / SUM(rnpg) OVER (), 2) AS rnpg_share_pct,
    ROUND(total_assets * 100.0 / SUM(total_assets) OVER (), 2) AS assets_share_pct,
    RANK() OVER (ORDER BY pnb DESC) AS rank_by_pnb,
    RANK() OVER (ORDER BY rnpg DESC) AS rank_by_rnpg
FROM dbo.fact_bank_kpis_2025;
GO

-- 2. View ديال المخاطر، السيولة، والملاءة المالية
CREATE OR ALTER VIEW dbo.vw_bank_risk_and_solvency_2025 AS
SELECT
    bank_name,
    year,
    cost_of_risk,
    cost_of_risk_pct,
    cost_of_risk_bps,
    ldr_pct,
    tier1_ratio_pct,
    solvency_ratio_pct,
    CASE
        WHEN ldr_pct > 100 THEN N'Tension Liquidité (LDR > 100%)'
        WHEN ldr_pct BETWEEN 90 AND 100 THEN N'Équilibré (90%-100%)'
        ELSE N'Excédent Liquidité (LDR < 90%)'
    END AS liquidity_profile,
    RANK() OVER (ORDER BY cost_of_risk_pct ASC) AS rank_lowest_risk
FROM dbo.fact_bank_kpis_2025;
GO