import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

REQUIRED_COLUMNS = [
    "merchant_id",
    "settlement_amount",
    "expected_amount",
    "delay_hours",
    "chargeback_flag",
    "streak_days",
]


def detect_settlement_drift(
    df: pd.DataFrame,
    drift_threshold_pct: float = 5.0,
    delay_threshold_hours: float = 48.0,
    critical_streak_days: int = 3,
) -> pd.DataFrame:
    data = df.copy()

    missing = [col for col in REQUIRED_COLUMNS if col not in data.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    data["settlement_amount"] = pd.to_numeric(data["settlement_amount"], errors="coerce").fillna(0.0)
    data["expected_amount"] = pd.to_numeric(data["expected_amount"], errors="coerce").fillna(0.0)
    data["delay_hours"] = pd.to_numeric(data["delay_hours"], errors="coerce").fillna(0.0)
    data["streak_days"] = pd.to_numeric(data["streak_days"], errors="coerce").fillna(0).astype(int)

    if data["chargeback_flag"].dtype == bool:
        data["chargeback_flag_num"] = data["chargeback_flag"].astype(int)
    else:
        data["chargeback_flag_num"] = (
            data["chargeback_flag"]
            .astype(str)
            .str.strip()
            .str.lower()
            .isin(["1", "true", "yes", "y", "chargeback"])
            .astype(int)
        )

    expected_safe = data["expected_amount"].replace(0, np.nan)
    data["drift_pct"] = (
        (data["expected_amount"] - data["settlement_amount"]) / expected_safe * 100.0
    ).fillna(0.0).round(2)

    quarantine_mask = (data["drift_pct"] > drift_threshold_pct) | (
        data["delay_hours"] > delay_threshold_hours
    )
    data["quarantine_status"] = np.where(quarantine_mask, "QUARANTINE", "CLEARED")

    critical_mask = (data["quarantine_status"] == "QUARANTINE") & (
        data["streak_days"] >= critical_streak_days
    )
    data["escalation_level"] = np.where(
        critical_mask,
        "CRITICAL_ESCALATION",
        np.where(data["quarantine_status"] == "QUARANTINE", "WATCHLIST", "NORMAL"),
    )

    return data


def _reason_code(row: pd.Series) -> str:
    if row["quarantine_status"] == "CLEARED":
        return "Chargeback Spike" if row["chargeback_flag_num"] == 1 else "Cleared / Low Risk"
    if row["chargeback_flag_num"] == 1 and row["drift_pct"] > 8.0:
        return "Chargeback Spike + High Drift (>8%)"
    if row["chargeback_flag_num"] == 1:
        return "Chargeback Spike"
    if row["drift_pct"] > 8.0:
        return "High Drift (>8%)"
    if row["delay_hours"] > 48.0 or row["streak_days"] >= 3:
        return "Repeated Delay Streak"
    if row["drift_pct"] > 5.0:
        return "Moderate Drift (>5%)"
    return "Cleared / Low Risk"


def score_merchant_risk(df: pd.DataFrame) -> pd.DataFrame:
    data = df.copy()

    drift_component = np.clip(data["drift_pct"], 0, 25) * 2.0
    delay_component = np.clip(data["delay_hours"] / 96.0, 0, 1) * 20.0
    streak_component = np.clip(data["streak_days"] / 5.0, 0, 1) * 15.0
    chargeback_component = data["chargeback_flag_num"] * 15.0

    raw_score = drift_component + delay_component + streak_component + chargeback_component
    data["risk_score"] = np.clip(np.round(raw_score), 0, 100).astype(int)
    data["top_reason_code"] = data.apply(_reason_code, axis=1)

    return data


def get_sample_data() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "merchant_id": [
                "M_101", "M_102", "M_103", "M_104", "M_105",
                "M_106", "M_107", "M_108", "M_109", "M_110",
            ],
            "expected_amount": [100000, 85000, 120000, 50000, 95000, 60000, 150000, 70000, 40000, 110000],
            "settlement_amount": [89000, 84500, 106000, 49500, 83000, 59800, 148000, 60000, 39800, 99000],
            "delay_hours": [56, 12, 72, 6, 60, 18, 24, 52, 8, 50],
            "chargeback_flag": [1, 0, 1, 0, 0, 0, 1, 1, 0, 0],
            "streak_days": [4, 0, 3, 0, 3, 1, 1, 4, 0, 2],
        }
    )


st.set_page_config(page_title="Settlement Radar", layout="wide")
st.title("Settlement Radar")

with st.sidebar:
    drift_threshold = st.slider("Drift Threshold (%)", 0.0, 25.0, 5.0, 0.5)
    delay_threshold = st.slider("Delay Threshold (Hours)", 0.0, 120.0, 48.0, 1.0)
    critical_streak = st.slider("Critical Escalation Streak (Days)", 1, 10, 3, 1)
    uploaded_file = st.file_uploader("Upload Settlement CSV", type=["csv"])

raw_df = pd.read_csv(uploaded_file) if uploaded_file is not None else get_sample_data()

try:
    drifted_df = detect_settlement_drift(
        raw_df,
        drift_threshold_pct=drift_threshold,
        delay_threshold_hours=delay_threshold,
        critical_streak_days=critical_streak,
    )
    scored_df = score_merchant_risk(drifted_df)
except ValueError as exc:
    st.error(str(exc))
    st.stop()

total_settlements = float(scored_df["settlement_amount"].sum())
quarantined_amount = float(
    scored_df.loc[scored_df["quarantine_status"] == "QUARANTINE", "settlement_amount"].sum()
)
critical_merchants = int(
    scored_df.loc[scored_df["escalation_level"] == "CRITICAL_ESCALATION", "merchant_id"].nunique()
)
avg_drift_pct = float(scored_df["drift_pct"].mean()) if not scored_df.empty else 0.0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Settlements", f"{total_settlements:,.2f}")
c2.metric("Quarantined Amount", f"{quarantined_amount:,.2f}")
c3.metric("Critical Merchants", critical_merchants)
c4.metric("Avg Drift %", f"{avg_drift_pct:.2f}%")

chart_df = scored_df.copy()
chart_df["marker_size"] = chart_df["drift_pct"].clip(lower=0) + 5

fig = px.scatter(
    chart_df,
    x="drift_pct",
    y="risk_score",
    color="escalation_level",
    size="marker_size",
    hover_data=["merchant_id", "delay_hours", "streak_days", "quarantine_status", "top_reason_code"],
    title="Risk Score vs Drift %",
)
fig.add_vline(x=drift_threshold, line_dash="dash", line_color="red", annotation_text="Drift Threshold")
st.plotly_chart(fig, use_container_width=True)

display_cols = [
    "merchant_id",
    "expected_amount",
    "settlement_amount",
    "drift_pct",
    "delay_hours",
    "streak_days",
    "chargeback_flag_num",
    "quarantine_status",
    "escalation_level",
    "risk_score",
    "top_reason_code",
]
st.dataframe(scored_df[display_cols], use_container_width=True)

st.download_button(
    label="Download Audit Report (CSV)",
    data=scored_df[display_cols].to_csv(index=False).encode("utf-8"),
    file_name="settlement_audit_report.csv",
    mime="text/csv",
)
