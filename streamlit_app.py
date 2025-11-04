import streamlit as st
import pandas as pd
import json
import re
from streamlit_lottie import st_lottie

# ---------------------- PAGE CONFIG ----------------------
st.set_page_config(
    page_title="ROADSAFTEYGPT - Road Safety Intervention Recommender",
    page_icon="🚦",
    layout="wide"
)

# ---------------------- CUSTOM CSS ----------------------
st.markdown("""
<style>
body {
    background: linear-gradient(135deg, #0E1117 0%, #1B1E24 100%);
}
h1, h2, h3 {
    font-family: 'Poppins', sans-serif;
}
div.block-container {
    padding-top: 1rem;
}
.card {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 180, 0, 0.3);
    border-radius: 18px;
    padding: 25px;
    margin-bottom: 20px;
    box-shadow: 0 0 25px rgba(255, 180, 0, 0.15);
    transition: transform 0.3s ease, box-shadow 0.3s ease;
}
.card:hover {
    transform: scale(1.02);
    box-shadow: 0 0 35px rgba(255, 180, 0, 0.25);
}
.glass-box {
    background: rgba(255, 255, 255, 0.1);
    border-radius: 18px;
    padding: 20px;
    box-shadow: 0 0 20px rgba(255,180,0,0.1);
    border: 1px solid rgba(255,255,255,0.1);
}
.stButton button {
    background-color: #FFB400;
    color: black;
    border-radius: 10px;
    font-weight: 600;
    padding: 0.6em 1.2em;
    transition: 0.3s;
}
.stButton button:hover {
    background-color: #FFD84D;
    color: #000;
    transform: scale(1.03);
}
.metric-box {
    background: linear-gradient(135deg, rgba(255,180,0,0.15), rgba(255,180,0,0.05));
    border-radius: 10px;
    padding: 10px;
    text-align: center;
}
footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

# ---------------------- HEADER ----------------------
col1, col2, col3 = st.columns([1, 3, 1])
with col2:
    st.markdown("""
    <div style="text-align:center; padding-top: 10px;">
      <h1 style="color:#FFB400; font-weight:800; font-size:48px;">🚦 ROADSAFTEYGPT</h1>
      <h3 style="color:#E0E0E0;">AI-Powered Road Safety Intervention Recommender</h3>
      <p style="color:#B8B8B8;">Built on curated India-specific interventions referencing <b>IRC</b>, <b>MoRTH</b>, and <b>NCRB</b> data.</p>
    </div>
    """, unsafe_allow_html=True)

# Optional animation
try:
    with open("road_safety_animation.json") as f:
        animation = json.load(f)
    st_lottie(animation, height=180, key="anim")
except:
    pass

# ---------------------- LOAD DATABASE ----------------------
@st.cache_data
def load_data():
    return pd.read_csv("roadsafetygpt_interventions_seed.csv")

df = load_data()

# ---------------------- SCORING FUNCTION ----------------------
def norm(s): return re.sub(r"[^a-z0-9 ]+", " ", str(s).lower()).strip()
def token_set(s): return set([t for t in norm(s).split() if t])
def overlap(a, b): return len(a & b) / len(a | b) if a and b else 0

def score_record(rec, rt, issue, env):
    t_issue, t_env, t_rt = token_set(issue), token_set(env), token_set(rt)
    fields = {k: token_set(rec.get(k,"")) for k in ["problem_category","description","road_type_applicability","environmental_factors","tags"]}
    s = (
        0.35 * max(overlap(t_issue, fields["problem_category"]), overlap(t_issue, fields["description"])) +
        0.25 * max(overlap(t_env, fields["environmental_factors"]), overlap(t_env, fields["description"])) +
        0.25 * max(overlap(t_rt, fields["road_type_applicability"]), overlap(t_rt, fields["description"]))
    )
    india_fit = 0.05 if any(x in norm(rec.get("source_ref","")) for x in ["irc","morth","ncrb"]) else 0
    deploy = 0.05 if "low" in norm(rec.get("cost_level","")) else 0.03
    impact = 0.10 if "reduction" in norm(rec.get("expected_effect","")) else 0.05
    return s + india_fit + deploy + impact

def recommend(df, rt, issue, env, topk=3):
    df["_score"] = df.apply(lambda x: score_record(x, rt, issue, env), axis=1)
    return df.sort_values("_score", ascending=False).head(topk).to_dict(orient="records")

# ---------------------- INPUTS ----------------------
st.markdown("""
<div class='glass-box'>
<h3 style='color:#FFB400;'>🛣️ Input Parameters</h3>
</div>
""", unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)
with c1: rt = st.selectbox("Road Type", ["NH", "SH", "Urban Arterial", "Rural", "NH in town"])
with c2: issue = st.text_input("Safety Issue", "angle collisions at signal")
with c3: env = st.text_input("Environment", "night")

go = st.button("✨ Get Recommendations", use_container_width=True)

# ---------------------- METRICS ----------------------
m1, m2, m3 = st.columns(3)
with m1: st.markdown("<div class='metric-box'><h4>Relevant Interventions</h4><h2>15</h2></div>", unsafe_allow_html=True)
with m2: st.markdown("<div class='metric-box'><h4>Data Sources</h4><h2>MoRTH | NCRB | IRC</h2></div>", unsafe_allow_html=True)
with m3: st.markdown("<div class='metric-box'><h4>Avg Implementation</h4><h2>Weeks–Months</h2></div>", unsafe_allow_html=True)

# ---------------------- OUTPUT ----------------------
if go:
    with st.spinner("Analyzing context and retrieving optimal interventions..."):
        results = recommend(df, rt, issue, env)
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown(f"### 🎯 Best-Matched Interventions for **{issue.title()}** on **{rt}** ({env})")

    for r in results:
        st.markdown(f"""
        <div class='card'>
          <h3 style='color:#FFB400;'>🧩 {r['intervention_name']}</h3>
          <p><b>Why this works:</b> {r['description']}</p>
          <p><b>Design Notes:</b> {r['design_notes']}</p>
          <p><b>Expected Effect:</b> {r['expected_effect']}</p>
          <p><b>💰 Cost:</b> {r['cost_level']} &nbsp;&nbsp; <b>⏱ Time:</b> {r['time_to_implement']}</p>
          <span style='background-color:#FFB400; color:black; padding:5px 10px; border-radius:8px; font-weight:600;'>📚 {r['source_ref']}</span>
        </div>
        """, unsafe_allow_html=True)

    st.success("✅ Recommendations generated successfully!")

# ---------------------- FOOTER ----------------------
st.markdown("""
<hr>
<p style='text-align:center; color:#999; font-size:14px;'>
Made with ❤️ for <b>NRSH Hackathon 2025</b><br>
by <b>Shrushti Wakchaure</b> | AI for Safer Roads 🚗
</p>
""", unsafe_allow_html=True)
