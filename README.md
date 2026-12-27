🛡️ Settlement Risk Explainable Hub

📌 What Is This Project?

Settlement Risk Explainable Hub is an interactive Python and Streamlit application built to audit merchant settlements, detect payout drift, quarantine risky transactions, and explain every single alert with clear, human-readable reason codes instead of a black-box score.

Rather than forcing reviewers to guess why a merchant or transaction was flagged, the application brings together rule-based auditing, risk scoring, interactive filtering, and downloadable reporting inside one clean web interface.

💡 Why Is It Useful?

Payment, FinTech, and finance operations teams process thousands of merchant settlements every day. Even small payout mismatches, delayed transfers, or repeated chargeback spikes can quietly grow into major revenue leakage if they are not caught early.

This project helps teams:

1. Spot settlement discrepancies and SLA delays immediately instead of hunting through raw spreadsheets
2. Understand the exact root cause behind every flagged record using clear reason codes
3. Test stricter or looser risk rules live using sidebar sliders without editing any code
4. Export clean, audit-ready CSV reports in one click for review or escalation

✨ Key Points

1. 🚨 Automated Quarantine Engine: Classifies every settlement as CLEARED, QUARANTINE, or CRITICAL_ESCALATION using drift percentage, delay hours, and consecutive delay streaks.
2. 🔍 Explainable Reason Codes: Surfaces the primary risk driver behind each flagged transaction (such as high drift, repeated delay streak, or chargeback spike).
3. 🎛️ Live Threshold Controls: Interactive sidebar sliders let users adjust Drift Threshold (%) and Delay Threshold (Hours) and watch metrics and charts update in real time.
4. 📂 CSV Upload & Instant Export: Upload your own settlements dataset to audit instantly, or download the filtered risk report as a CSV file.
5. 📈 Visual Risk Breakdown: Pairs risk scores against drift percentages alongside top-level KPI cards for Total Settlements, Quarantined Amount, Critical Merchants, and Average Drift.

🎯 What You Will Like About It

Most risk tools only hand you a number and leave you wondering what to do next. This hub turns raw settlement tables into a clear, actionable story—showing which merchant looks risky, why they were flagged, how much payout is at risk, and which case needs attention first.

👥 Who Is This For?

1. Risk & Fraud Analysts: Quickly review high-risk payouts and prioritize critical escalations.
2. Finance & Operations Teams: Monitor daily settlement accuracy and prevent revenue leakage.
3. Recruiters & Engineers: Explore an end-to-end, interactive data analytics and explainability workflow that runs directly in the browser.

🔗 Links

GitHub Repository:https://github.com/techrabiya/settlement-risk-explainable-hub

Live Streamlit App:https://settlement-risk-explainable-app-vdplzdgdjr7dhy9sx35jp6.streamlit.app/

👩‍💻 Creator
  Rabiya (13-year-old aspiring data scientist & developer)
