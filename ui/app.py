import pandas as pd
import requests
import streamlit as st

API = "http://127.0.0.1:8000/api"
http = requests.Session()
http.trust_env = False  # never send localhost calls through a corporate proxy

st.title("Offline Skills POC")
try:
    skills = {s["name"]: s for s in http.get(f"{API}/skills", timeout=10).json()}
except requests.RequestException:
    st.error("Backend not reachable. Start FastAPI first (see README).")
    st.stop()
if not skills:
    st.warning("No skills found under .github/skills")
    st.stop()

skill = skills[st.selectbox("Skill", list(skills))]
st.caption(skill["description"])
file = st.file_uploader("CSV file", type="csv")
if not file:
    st.stop()

cols = list(pd.read_csv(file, nrows=5).columns)
date_col = st.selectbox("Date column", cols)
value_col = st.selectbox("Value column", cols, index=min(1, len(cols) - 1))
window = st.slider("Trend window (rows)", 5, 90, 14)
threshold = st.slider("Threshold (robust z-score)", 2.0, 10.0, 3.5, 0.5)

if st.button("Run", type="primary"):
    r = http.post(f"{API}/run/{skill['id']}", timeout=90,
                  files={"file": (file.name, file.getvalue())},
                  data={"date_col": date_col, "value_col": value_col,
                        "window": window, "threshold": threshold})
    if r.ok:
        st.session_state.result = r.json()
    else:
        st.session_state.pop("result", None)
        st.error(r.json().get("detail", r.text) if "json" in r.headers.get("content-type", "") else r.text)

res = st.session_state.get("result")
if res:
    st.metric("Anomalies", res["anomaly_count"])
    st.line_chart(pd.DataFrame(res["series"]).set_index("date")[["value", "expected"]])
    st.dataframe(pd.DataFrame(res["anomalies"]))

    st.subheader("Copilot analysis")
    st.write("In Copilot Chat (Agent mode), send:")
    st.code(f"Follow #file:runs/{res['run_id']}/prompt.md", language=None)
    if st.button("Load analysis"):
        text = http.get(f"{API}/runs/{res['run_id']}/analysis", timeout=10).json()["text"]
        st.markdown(text) if text else st.info("No analysis.md yet.")
