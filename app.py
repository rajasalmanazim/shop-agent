import html
import streamlit as st
import agent
import tools
st.set_page_config(page_title="Shop Order Agent", page_icon="🛒", layout="wide")

st.markdown("""
<style>
.hero {background: linear-gradient(90deg,#2E7D32,#F9A825); padding:22px 26px;
       border-radius:14px; color:white; margin-bottom:18px;}
.hero h1 {margin:0; color:white;} .hero p {margin:4px 0 0; opacity:.95;}
.entry {padding:10px 14px; border-radius:10px; margin:6px 0; border-left:6px solid;
        background:white; color:#3E2723;}
.think {border-color:#6A1B9A;} .act {border-color:#EF6C00;}
.observe {border-color:#1565C0;} .human {border-color:#2E7D32;}
.done {border-color:#2E7D32; background:#E8F5E9;}
.error, .stop {border-color:#C62828; background:#FFEBEE;}
.tag {font-weight:700; font-size:12px; letter-spacing:.5px;}
.approve-box {background:#FFF3CD; border:2px solid #F9A825; border-radius:12px; padding:14px;}
div.stButton > button {border-radius:10px; font-weight:600;}
</style>
<div class="hero"><h1>🛒 Shop Order Agent</h1>
<p>Think → Act → Observe. A human approves every change.</p></div>
""", unsafe_allow_html=True)

if "state" not in st.session_state:
    st.session_state.state = agent.new_state()
state = st.session_state.state

TAGS = {"think": "🧠 THINK", "act": "🔧 ACT", "observe": "👀 OBSERVE",
        "human": "🙋 HUMAN", "done": "✅ DONE", "error": "⚠️ ERROR", "stop": "⛔ STOP"}

left, right = st.columns([3, 2])

with left:
    busy = state["done"] or state["pending"] is not None
    c1, c2, c3 = st.columns(3)
    if c1.button("▶ Next step", disabled=busy, use_container_width=True):
        agent.step(state)
        st.rerun()
    if c2.button("⏩ Run to approval", disabled=busy, use_container_width=True):
        while not state["done"] and not state["pending"]:
            agent.step(state)
        st.rerun()
    if c3.button("🔄 Reset", use_container_width=True):
        st.session_state.state = agent.new_state()
        st.rerun()

    st.progress(min(state["steps"] / agent.MAX_STEPS, 1.0),
                text=f"Step {state['steps']} / {agent.MAX_STEPS}")

    if state["pending"]:
        p = state["pending"]
        st.markdown('<div class="approve-box"><b>⚠️ The agent wants to make a change. Approve?</b></div>',
                    unsafe_allow_html=True)
        st.code(f"{p['tool']}({p['args']})", language="python")
        a, b = st.columns(2)
        if a.button("✅ Approve", type="primary", use_container_width=True):
            agent.resolve(state, True)
            st.rerun()
        if b.button("❌ Reject", use_container_width=True):
            agent.resolve(state, False)
            st.rerun()

    st.subheader("Step log")
    if not state["log"]:
        st.info("Click **Next step** to start.")
    for e in state["log"]:
        st.markdown(
            f'<div class="entry {e["type"]}"><span class="tag">{TAGS.get(e["type"], e["type"])}</span><br>'
            f'{html.escape(str(e["text"]))}</div>', unsafe_allow_html=True)

with right:
    st.subheader("📥 Incoming orders")
    st.code(open("data/orders.txt").read())
    st.subheader("📦 Stock")
    import pandas as pd
    st.dataframe(pd.read_csv("data/stock.csv"), use_container_width=True, hide_index=True)
    st.subheader("✉️ Saved drafts")
    try:
        st.code(open("data/drafts.txt").read())
    except FileNotFoundError:
        st.caption("No drafts yet.")
