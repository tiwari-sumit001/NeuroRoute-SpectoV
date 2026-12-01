import streamlit as st
import pandas as pd
from router import estimate, answer, DOCS

st.set_page_config(page_title="NeuroRoute | Adaptive AI", page_icon="◈", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
:root{--bg:#080c14;--panel:#0e1522;--panel2:#111b2c;--line:#24324a;--text:#e8f0ff;--muted:#8fa1ba;--cyan:#67e8f9;--blue:#4e8cff;--lime:#b9f27c;--orange:#ffb86b}
.stApp{background:radial-gradient(ellipse at 82% 0%,rgba(38,86,160,.18),transparent 34%),radial-gradient(ellipse at 8% 20%,rgba(31,183,180,.08),transparent 28%),var(--bg);color:var(--text);font-family:'Manrope',sans-serif}
.block-container{max-width:1440px;padding:1.1rem 3rem 4rem}
header[data-testid="stHeader"]{background:rgba(8,12,20,.72)}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0d1421,#0a101a);border-right:1px solid var(--line)}
[data-testid="stSidebar"]>div{padding-top:1.4rem}
[data-testid="stMetric"]{background:linear-gradient(145deg,#111c2d,#0d1420);border:1px solid var(--line);border-radius:15px;padding:17px 18px;box-shadow:0 10px 30px rgba(0,0,0,.12)}
[data-testid="stMetricLabel"]{color:var(--muted);font-size:.78rem;text-transform:uppercase;letter-spacing:.09em}
[data-testid="stMetricValue"]{color:var(--text);font-weight:800}
[data-testid="stVerticalBlockBorderWrapper"]{background:linear-gradient(150deg,rgba(17,27,44,.94),rgba(12,19,31,.94));border:1px solid var(--line);border-radius:18px}
.stButton>button{border:1px solid #3b6cb4;border-radius:11px;background:linear-gradient(100deg,#3479ef,#4c99fa);color:#fff;font-weight:800;min-height:46px;box-shadow:0 8px 22px rgba(45,112,228,.2);transition:.2s}
.stButton>button:hover{border-color:var(--cyan);color:#fff;transform:translateY(-1px);box-shadow:0 10px 28px rgba(65,180,255,.26)}
.stTextArea textarea,.stSelectbox div[data-baseweb="select"],.stFileUploader section{background:#0a111c!important;border-color:#273852!important;border-radius:11px!important;color:var(--text)!important}
.stTextArea label,.stSelectbox label,.stSlider label,.stFileUploader label{color:#c4d2e7!important;font-weight:700}
.stTabs [data-baseweb="tab-list"]{gap:8px;border-bottom:1px solid var(--line)}
.stTabs [data-baseweb="tab"]{color:var(--muted);border-radius:10px 10px 0 0;padding:10px 16px}
.stTabs [aria-selected="true"]{color:var(--cyan)!important;border-bottom:2px solid var(--cyan)!important}
hr{border-color:var(--line)!important}
.eyebrow{font-family:'DM Mono',monospace;color:var(--cyan);font-size:.76rem;letter-spacing:.16em;text-transform:uppercase}
.hero{position:relative;overflow:hidden;padding:30px 34px 28px;border:1px solid #253b59;border-radius:22px;background:linear-gradient(115deg,rgba(16,29,49,.98),rgba(12,20,34,.92) 55%,rgba(19,31,49,.88));box-shadow:0 24px 70px rgba(0,0,0,.24);margin:4px 0 22px}
.hero:after{content:'◈';position:absolute;right:5%;top:-48px;font-size:210px;line-height:1;color:rgba(103,232,249,.055);transform:rotate(-14deg)}
.hero h1{font-size:clamp(2.5rem,5vw,4rem);letter-spacing:-.065em;line-height:1;margin:12px 0 10px;color:#f3f7ff;font-weight:800}
.hero p{color:#a9bbd2;font-size:1.02rem;max-width:730px;margin:0}
.hero strong{color:var(--cyan)}
.section-title{font-size:1.1rem;font-weight:800;letter-spacing:-.02em;margin:0 0 3px}
.section-note{font-size:.84rem;color:var(--muted);margin:0 0 14px}
.card-title{font-size:.75rem;color:var(--muted);text-transform:uppercase;letter-spacing:.1em}
.card-value{font-size:1.25rem;font-weight:800;margin-top:7px;color:#f1f6ff}
.card-copy{font-size:.83rem;color:var(--muted);line-height:1.55;margin-top:5px}
.route-chip{display:inline-block;margin:4px 5px 4px 0;padding:7px 10px;border:1px solid #2d4867;background:#0d1a2b;border-radius:8px;color:#bbd4f4;font:500 .76rem 'DM Mono',monospace}
.route-active{border-color:#2c89a1;color:var(--cyan);background:#0b222c}
.status-dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--lime);box-shadow:0 0 10px var(--lime);margin-right:8px}
.answer{background:linear-gradient(145deg,#101c2b,#0d1623);border:1px solid #273a53;border-radius:16px;padding:22px 24px;line-height:1.75}
.answer-head{font:500 .73rem 'DM Mono',monospace;letter-spacing:.13em;color:var(--lime);text-transform:uppercase;margin-bottom:10px}
.step{background:#0e1724;border:1px solid var(--line);border-radius:14px;padding:16px;height:100%}
.step-num{font:500 .7rem 'DM Mono',monospace;color:var(--cyan);letter-spacing:.1em}
.step h4{font-size:.98rem;color:#edf4ff;margin:7px 0}
.step p{font-size:.82rem;color:var(--muted);line-height:1.55;margin:0}
[data-testid="stAlert"]{border-radius:12px}
footer{visibility:hidden}
</style>
""", unsafe_allow_html=True)

examples={
    "Easy · calculator":"What is 18% of 250?",
    "Knowledge · RAG":"According to our deployment docs, how do I keep API keys secure? Cite the source.",
    "Complex · verify":"Compare the security and operational risks of deploying an AI service to production, then recommend a verification checklist."
}

with st.sidebar:
    st.markdown('<div class="eyebrow">NEUROROUTE / CONTROL</div>',unsafe_allow_html=True)
    st.markdown("### Request setup")
    preset=st.selectbox("Quick scenario",["Custom",*examples.keys()],label_visibility="visible")
    default=examples.get(preset,"Ask anything or choose a demo scenario above.")
    query=st.text_area("Your request",value=default,height=130,help="This is the input NeuroRoute analyzes and routes.")
    risk=st.select_slider("Risk sensitivity",["Low","Normal","High"],value="Normal")
    latency=st.selectbox("Compute preference",["Fast","Balanced","Expanded"],index=1)
    uploaded=st.file_uploader("Add private knowledge",type=["txt","md"],help="TXT or Markdown files are used only for this session.")
    run=st.button("▶   Run adaptive route",type="primary",use_container_width=True)
    st.markdown("<div class='card-copy'><span class='status-dot'></span>Local demo ready<br><br>No API key? The built-in calculator and RAG paths still work. Add an optional provider key in <code>.env</code> for live LLM answers.</div>",unsafe_allow_html=True)

# Prepare the request's temporary knowledge set.
docs=list(DOCS)
if uploaded:
    try: docs.insert(0,{"title":uploaded.name,"text":uploaded.getvalue().decode("utf-8",errors="ignore")[:20000]})
    except Exception: pass

# Top brand and concise challenge framing.
st.markdown("""<div class="hero"><div class="eyebrow">SPECTOV NATIONAL HACKATHON &nbsp; / &nbsp; SNH-AI-02</div><h1>Neuro<span style="color:#67e8f9">Route</span></h1><p>An adaptive AI inference console. <strong>Every request gets its own route</strong> - use retrieval, tools and verification only when the task calls for them.</p></div>""",unsafe_allow_html=True)

# Live route preview responds to the current request and controls.
preview=estimate(query or " ",risk,latency)
left,right=st.columns([1.16,.84],gap="large")
with left:
    with st.container(border=True):
        st.markdown('<div class="eyebrow">01 / INPUT</div><div class="section-title">Give NeuroRoute a task</div><div class="section-note">Pick a preset or describe the work you need done.</div>',unsafe_allow_html=True)
        st.markdown(f'<div class="route-chip">Risk: {risk}</div><div class="route-chip">Budget: {latency}</div><div class="route-chip">{len(query.split()) if query else 0} words</div>',unsafe_allow_html=True)
        st.markdown('<div class="card-copy" style="margin-top:12px">Try the three presets: lightweight calculation, knowledge-grounded RAG, and high-complexity verification.</div>',unsafe_allow_html=True)
with right:
    with st.container(border=True):
        st.markdown('<div class="eyebrow">02 / ROUTE PREVIEW</div><div class="section-title">Planned execution graph</div><div class="section-note">This plan changes with the request.</div>',unsafe_allow_html=True)
        chips=[]
        for node in preview.nodes:
            label=node.replace("_"," ").upper()
            chips.append(f'<span class="route-chip route-active">{label}</span>')
        st.markdown("".join(chips),unsafe_allow_html=True)
        st.markdown(f'<div class="card-copy" style="margin-top:10px">{preview.reason}</div>',unsafe_allow_html=True)

# Execute only when requested.
if run and query.strip():
    route=preview
    result=answer(query,route,docs)
    st.session_state["last_result"]={**result,"query":query}
res=st.session_state.get("last_result")

if res:
    st.markdown("<br>",unsafe_allow_html=True)
    st.markdown('<div class="eyebrow">03 / RESULT</div><div class="section-title">Inference report</div><div class="section-note">Answer, evidence and resource use for this request.</div>',unsafe_allow_html=True)
    route=res["route"]
    m1,m2,m3,m4=st.columns(4)
    m1.metric("Model tier",route["tier"].upper(),help="Selected by the complexity estimator.")
    m2.metric("Complexity",f'{route["complexity"]:.2f}',help="Prototype heuristic score from 0 to 1.")
    m3.metric("Confidence",f'{res["confidence"]:.0%}',help="Prototype confidence estimate; calibrate before production use.")
    m4.metric("Latency",f'{res["latency_ms"]:.1f} ms',help="Measured local wall time for this response.")
    outleft,outright=st.columns([1.15,.85],gap="large")
    with outleft:
        with st.container(border=True):
            st.markdown('<div class="eyebrow">ANSWER</div>',unsafe_allow_html=True)
            st.markdown(f'<div class="answer"><div class="answer-head">NeuroRoute response</div>{res["answer"]}</div>',unsafe_allow_html=True)
            if res["sources"]:
                st.markdown("**Retrieved evidence**")
                for src in res["sources"]: st.caption(f'[{src["title"]}] - relevance {src["score"]:.2f}')
    with outright:
        with st.container(border=True):
            st.markdown('<div class="eyebrow">TRACE / RESOURCE USE</div>',unsafe_allow_html=True)
            st.markdown(f'<div class="route-chip">Estimated cost: ${res["cost_usd"]:.6f}</div><div class="route-chip">Escalated: {"YES" if res["escalated"] else "NO"}</div>',unsafe_allow_html=True)
            st.markdown("<br>".join(f'<span class="route-chip route-active">{n.replace("_"," ")}</span>' for n in route["nodes"]),unsafe_allow_html=True)
            st.markdown(f'<div class="card-copy" style="margin-top:12px">{route["reason"]}</div>',unsafe_allow_html=True)
            st.progress(res["confidence"],text=f'Confidence gate: {res["confidence"]:.0%}')
else:
    st.info("**Ready when you are.** Pick an example in the left panel, then click **Run adaptive route**. The route preview above updates to show the plan before execution.")

st.markdown("<br>",unsafe_allow_html=True)
t1,t2,t3=st.tabs(["How it works","Benchmark","Challenge fit"])
with t1:
    st.markdown("### From prompt to a tailored compute path")
    s1,s2,s3,s4=st.columns(4)
    for col,num,title,desc in [
        (s1,"01","Estimate","Read task cues, request length, risk and budget to estimate complexity."),
        (s2,"02","Plan","Build a temporary graph: select model tier, retrieval and tools only when needed."),
        (s3,"03","Execute","Run the selected component. Retrieved passages are shown with relevance scores."),
        (s4,"04","Check & stop","Estimate confidence, verify/escalate once when needed, then stop within budget.")]:
        with col: st.markdown(f'<div class="step"><div class="step-num">STEP {num}</div><h4>{title}</h4><p>{desc}</p></div>',unsafe_allow_html=True)
    st.markdown("#### Inputs and outputs")
    io1,io2=st.columns(2)
    with io1:
        with st.container(border=True):
            st.markdown("**INPUT**\n\nNatural-language request, optional risk sensitivity, compute preference, and optional TXT/MD knowledge file.")
    with io2:
        with st.container(border=True):
            st.markdown("**OUTPUT**\n\nAnswer, selected model tier, execution graph, confidence, retrieved sources, latency, estimated cost and escalation status.")
    st.caption("Complexity and confidence are explainable prototype heuristics, not calibrated production scores.")
with t2:
    st.markdown("### Adaptive route vs fixed pipeline")
    st.markdown('<div class="section-note">A repeatable relative compute-unit proxy. Fixed route always selects strong model + retrieval + verification.</div>',unsafe_allow_html=True)
    cases=[("Greeting","Hi, thanks!","Low"),("Arithmetic","What is 12% of 500?","Normal"),("Product knowledge","According to our deployment docs, how do I keep API keys secure?","Normal"),("Complex production risk","Compare production security risks and recommend a verification checklist.","High")]
    rows=[]
    for name,q,r in cases:
        rt=estimate(q,r,"Balanced"); units={"fast":1,"medium":3,"strong":7}[rt.tier]
        adaptive=units+(2 if rt.retrieve else 0)+(2 if rt.verify else 0)+(1 if rt.tool!="none" else 0)
        rows.append({"Workload":name,"Adaptive path":" → ".join(rt.nodes),"Adaptive units":adaptive,"Fixed units":11,"Relative savings":f'{(1-adaptive/11)*100:.0f}%'})
    df=pd.DataFrame(rows)
    st.dataframe(df,use_container_width=True,hide_index=True)
    avg=df["Adaptive units"].mean();st.metric("Average relative compute-unit reduction",f'{(1-avg/11)*100:.0f}%')
    st.caption("Relative units compare orchestration choices; they are not measured cost, speed or answer-quality results. Validate with a labeled dataset and live provider metrics.")
with t3:
    st.markdown("### Built for SNH-AI-02")
    fit=[("3+ computational components","Fast / medium / strong tiers, retrieval, calculator and confidence/verifier path"),("Dynamic routing","Request-specific model and tool graph preview plus execution trace"),("Confidence and escalation","Visible confidence score and bounded escalation indicator"),("Cost and latency","Observed local wall time plus estimated token cost"),("Fixed-pipeline comparison","Repeatable adaptive-vs-fixed compute proxy in Benchmark")]
    for a,b in fit:
        st.markdown(f"**{a}**  \n<span style='color:#8fa1ba'>{b}</span>",unsafe_allow_html=True)
    st.warning("Demo fallback and benchmark are transparent prototype logic. Configure provider models and run a quality evaluation before presenting real-world performance claims.")
    st.markdown("Official challenge: [SpectoV AI track](https://snh.hiringspectov.com/tracks/ai/)")
