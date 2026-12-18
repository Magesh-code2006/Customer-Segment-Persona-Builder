import os
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
import core

load_dotenv()
st.set_page_config(page_title="Persona Builder", page_icon="🎯", layout="wide")

SEG = {"Champions": ("🏆", "#16a34a"), "Loyal": ("💙", "#2563eb"),
       "At Risk": ("⚠️", "#d97706"), "Lost": ("💤", "#6b7280")}
ORDER = list(SEG)

st.markdown("""
<style>
.block-container{padding-top:2rem;max-width:1200px}
.hero{padding:2rem 2.2rem;border-radius:20px;color:#fff;margin-bottom:1.2rem;
  background:linear-gradient(135deg,#4f46e5 0%,#7c3aed 55%,#db2777 100%);box-shadow:0 10px 30px rgba(79,70,229,.25)}
.hero h1{margin:0 0 .3rem 0;font-size:2.1rem;color:#fff}
.hero p{margin:0;opacity:.92;font-size:1.02rem;max-width:760px}
.pill{display:inline-block;padding:.15rem .7rem;border-radius:999px;font-size:.75rem;font-weight:600;
  background:rgba(255,255,255,.18);margin:0 .4rem .8rem 0}
.step{padding:1rem 1.1rem;border-radius:14px;border:1px solid rgba(128,128,128,.25);background:rgba(128,128,128,.07);height:100%}
.step b{display:block;margin-bottom:.2rem}
.badge{display:inline-block;padding:.2rem .75rem;border-radius:999px;color:#fff;font-weight:600;font-size:.85rem}
div[data-testid="stMetric"]{background:rgba(128,128,128,.07);border:1px solid rgba(128,128,128,.25);
  padding:.8rem 1rem;border-radius:14px}
div[data-testid="stVerticalBlockBorderWrapper"]{border-radius:16px}
.stButton>button{border-radius:12px;font-weight:600}
</style>""", unsafe_allow_html=True)

# ---------------- state ----------------
ss = st.session_state
ss.setdefault("file_nonce", 0); ss.setdefault("key_nonce", 0)

def env_key():
    try: return st.secrets["GROQ_API_KEY"]
    except Exception: return os.getenv("GROQ_API_KEY")

# ---------------- sidebar ----------------
with st.sidebar:
    st.markdown("## 🎯 Persona Builder")
    st.caption("Control panel")

    st.markdown("### 🔑 API key")
    typed = st.text_input("Groq API key", type="password", placeholder="gsk_...",
                          key=f"key_{ss.key_nonce}", help="Kept in memory for this session only. Never saved or sent to GitHub.")
    api_key = typed.strip() or env_key()
    if typed.strip(): st.success("Using the key you entered", icon="✅")
    elif api_key: st.info("Using key from Secrets / .env", icon="🔒")
    else: st.warning("No key yet. Enter one to generate personas.", icon="⚠️")
    if typed and st.button("🗑️ Remove key", use_container_width=True):
        ss.key_nonce += 1; ss.pop("res", None); st.rerun()

    st.divider()
    st.markdown("### 📂 Data")
    src = st.radio("Source", ["Upload CSV", "Sample CSV"], horizontal=True, label_visibility="collapsed")
    up = None
    if src == "Upload CSV":
        up = st.file_uploader("customer_purchases.csv", type="csv", key=f"file_{ss.file_nonce}")
        if up and st.button("🗑️ Remove CSV", use_container_width=True):
            ss.file_nonce += 1; ss.pop("res", None); st.rerun()
    else:
        up = "data/customer_purchases.csv"; st.caption("Using the built-in synthetic sample (300 customers).")

    with st.expander("📋 Required CSV format", expanded=True):
        st.dataframe(pd.DataFrame({
            "Column": core.REQUIRED,
            "Meaning": ["Masked ID", "Tier 1 / 2 / 3", "Date", "Orders, last 12 months",
                        "Spend, last 12 months (INR)", "Most purchased category"]}),
            hide_index=True, use_container_width=True)
    st.divider()
    st.caption(f"Model: `{core.MODEL}`  \nPrompt: `{core.PROMPT_VERSION}`")

# ---------------- hero + aim ----------------
st.markdown("""
<div class="hero">
  <span class="pill">Generative AI · Mini-Project 58</span><span class="pill">RFM + LLM</span>
  <h1>Customer Segment Persona Builder</h1>
  <p><b>Aim:</b> turn raw purchase summaries into clear customer groups, then into ready-to-use marketing
  personas, campaign offers and SMS drafts, so marketers know who to talk to and what to say.</p>
</div>""", unsafe_allow_html=True)

c = st.columns(4)
for col, (t, d) in zip(c, [("1 · Upload", "Add your CSV from the sidebar"),
                           ("2 · Segment", "pandas scores Recency, Frequency, Monetary"),
                           ("3 · Summarise", "Only segment-level totals are shared with the AI"),
                           ("4 · Personas", "Persona, 2 offers and an SMS per segment")]):
    col.markdown(f'<div class="step"><b>{t}</b>{d}</div>', unsafe_allow_html=True)
st.write("")

if up is None:
    st.info("👈 Upload a CSV in the sidebar, or switch to the sample data, to get started.")
    st.stop()
try:
    df = core.assign_segments(core.load_and_validate(up))
except Exception as e:
    st.error(f"Could not process file: {e}"); st.stop()
stats = core.segment_stats(df)

# ---------------- overview ----------------
m = st.columns(4)
m[0].metric("Customers", f"{len(df):,}")
m[1].metric("Segments", len(stats))
m[2].metric("Total spend (12m)", f"₹{df['spend_12m'].sum():,.0f}")
m[3].metric("Avg orders / customer", f"{df['orders_12m'].mean():.1f}")

c1, c2 = st.columns(2)
with c1.container(border=True):
    st.markdown("**Customers per segment**"); st.bar_chart(stats["customers"], color="#7c3aed")
with c2.container(border=True):
    st.markdown("**Total spend per segment (INR)**"); st.bar_chart(stats["total_spend"], color="#db2777")
with st.expander("📊 Segment statistics (the only data the AI sees)"):
    st.dataframe(stats, use_container_width=True)
with st.expander("🔎 Preview uploaded data"):
    st.dataframe(df.head(20), use_container_width=True)

# ---------------- personas ----------------
st.markdown("## ✨ Personas")
if st.button("Generate personas", type="primary"):
    if not api_key:
        st.error("Add your Groq API key in the sidebar first.")
    else:
        client, res = core.make_client(api_key), {}
        bar = st.progress(0.0, text="Writing personas...")
        for i, (name, row) in enumerate(stats.iterrows()):
            res[name] = core.generate(client, name, row); bar.progress((i + 1) / len(stats), text=f"Done: {name}")
        bar.empty(); ss["res"] = res

res = ss.get("res", {})
names = [n for n in ORDER if n in res and n in stats.index]
for i in range(0, len(names), 2):
    cols = st.columns(2)
    for col, name in zip(cols, names[i:i + 2]):
        out, prompt, err = res[name]
        icon, color = SEG[name]; n = int(stats.loc[name, "customers"])
        with col.container(border=True):
            st.markdown(f'<span class="badge" style="background:{color}">{icon} {name}</span>', unsafe_allow_html=True)
            st.caption(f"{n} customers · ₹{stats.loc[name,'avg_spend']:,.0f} avg spend · top: {stats.loc[name,'top_category']}")
            if n < core.MIN_SEGMENT: st.warning("Small segment: treat this persona with caution.")
            if err: st.error(f"AI output rejected after retry: {err}")
            else:
                st.write(out["persona"])
                st.markdown("**Campaign offers**")
                for o in out["offers"]: st.markdown(f"- {o}")
                st.info(f"📱 {out['sms']}")
                st.caption(f"SMS length: {len(out['sms'])}/160")
            with st.expander("🔒 What the AI saw (aggregates only)"): st.code(prompt)
