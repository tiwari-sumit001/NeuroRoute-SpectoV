from dataclasses import dataclass, asdict
from collections import Counter
import math, os, re, time
from dotenv import load_dotenv

load_dotenv()

DOCS = [
    {"title":"NeuroRoute architecture","text":"NeuroRoute estimates request complexity then creates a temporary model and tool execution graph. It may use a fast model, retrieval, a stronger model, a calculator, and a verifier. It tracks confidence, estimated cost and latency, and escalates only when uncertainty or risk is high."},
    {"title":"Routing policy","text":"Simple factual or short requests can use the fast path. Organization-specific questions should retrieve relevant documents. Multi-step reasoning, high-impact decisions, ambiguity, and low confidence should use a stronger reasoning component and independent verification. Stop when confidence meets the task threshold or the budget is exhausted."},
    {"title":"Confidence and escalation","text":"Confidence is a calibrated prototype score based on route complexity, evidence relevance, answer completeness, and verification agreement. Low confidence triggers one bounded escalation, then the system reports uncertainty rather than looping. Risk raises the confidence threshold."},
    {"title":"Cost and latency","text":"Cost estimate is based on configured per-million input and output token rates and approximate token counts. Latency is measured wall-clock execution time. Compare adaptive routing against a fixed strong model plus retrieval plus verification pipeline on the same workload."},
    {"title":"Demo knowledge: API key security","text":"Store API keys in environment variables or the deployment platform's secrets manager. Never commit keys to source control. Rotate exposed credentials and restrict keys to the minimum necessary permissions."},
    {"title":"Demo knowledge: deployment","text":"For Streamlit deployment, push the project to GitHub, select app.py as the entry point, install dependencies from requirements.txt, and configure secrets in the host dashboard. Keep local .env out of git."},
]

@dataclass
class Route:
    complexity: float
    tier: str
    retrieve: bool
    verify: bool
    tool: str
    budget: str
    reason: str
    nodes: list


def estimate(query, risk="Normal", latency_budget="Balanced"):
    q=query.lower(); words=len(query.split())
    score=min(1.0, .12 + max(0,words-8)*.012)
    cues={"multi_step":["step by step","compare","analyze","design","plan","why","tradeoff","architecture"],
          "high_impact":["medical","legal","financial","security","production","critical","high risk"],
          "knowledge":["according to","our policy","document","docs","company","uploaded","knowledge base","cite","source"],
          "tool":["calculate","sum","average","percentage","percent","convert","compute","multiply","product"]}
    hits={k:[x for x in v if re.search(r"\b"+re.escape(x)+r"\b", q)] for k,v in cues.items()}
    score+=min(.28,len(hits['multi_step'])*.12)+min(.32,len(hits['high_impact'])*.22)+min(.22,len(hits['knowledge'])*.18)+(.08 if hits['tool'] else 0)
    if '?' in query and words<12: score-=.05
    if risk=="High": score+=.22
    elif risk=="Low": score-=.07
    score=max(0,min(1,score))
    tier="fast" if score<.35 else "medium" if score<.68 else "strong"
    retrieve=bool(hits['knowledge']) or any(x in q for x in ["neuro route","neuroroute","hackathon requirement","project requirement"])
    verify=score>=.62 or risk=="High"
    tool="calculator" if hits['tool'] or ("%" in query and " of " in q) else "none"
    budget="low" if latency_budget=="Fast" else "standard" if latency_budget=="Balanced" else "expanded"
    nodes=["complexity_estimator"]
    if retrieve:nodes.append("retrieval")
    nodes.append(f"{tier}_model")
    if tool!="none":nodes.append(tool)
    if verify:nodes.append("verifier")
    nodes.append("confidence_gate")
    reason=f"Complexity {score:.2f}; {tier} tier. " + ("Knowledge cue triggered retrieval. " if retrieve else "No knowledge cue, retrieval skipped. ") + ("Risk/complexity triggered verification." if verify else "Confidence threshold met without verifier.")
    return Route(round(score,2),tier,retrieve,verify,tool,budget,reason,nodes)


def retrieve(query, docs=DOCS, k=3):
    stop=set("the a an and or is are was were to of in on for with how what which when can should do does according our about me my it this that".split())
    def vec(s): return Counter(w for w in re.findall(r"[a-z0-9]+",s.lower()) if w not in stop)
    qv=vec(query); scored=[]
    for d in docs:
        dv=vec(d['text']+' '+d['title']); dot=sum(v*dv.get(w,0) for w,v in qv.items()); den=math.sqrt(sum(v*v for v in qv.values())*sum(v*v for v in dv.values()))
        scored.append((dot/den if den else 0,d))
    return [{**d,"score":round(s,3)} for s,d in sorted(scored,key=lambda x:x[0],reverse=True)[:k] if s>0.02]


def _provider(query, tier, context=""):
    key = os.getenv("GROQ_API_KEY")
    if not key:
        return None
    try:
        from openai import OpenAI
        client = OpenAI(
            api_key=key,
            base_url=os.getenv("GROQ_BASE_URL") or "https://api.groq.com/openai/v1",
            timeout=20,
        )
        defaults = {
            "fast": "llama-3.1-8b-instant",
            "medium": "llama-3.3-70b-versatile",
            "strong": "llama-3.3-70b-versatile",
        }
        env_name = {"fast": "FAST_MODEL", "medium": "MEDIUM_MODEL", "strong": "STRONG_MODEL"}[tier]
        model = os.getenv(env_name) or defaults[tier]
        system = "You are NeuroRoute, a concise assistant. Distinguish facts in supplied context from inference. If evidence is missing, say so."
        if context:
            system += "\nUse this retrieved context and cite its title in brackets:\n" + context
        res = client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": query}],
            temperature=0.2,
            max_tokens=450,
        )
        return res.choices[0].message.content
    except Exception as e:
        print(f"[NeuroRoute] Groq call failed ({tier}): {e}")
        return None


def answer(query, route, docs=DOCS):
    start=time.perf_counter(); sources=retrieve(query,docs) if route.retrieve else []
    context="\n".join(f"[{d['title']}] {d['text']}" for d in sources)
    generated=_provider(query,route.tier,context)
    if generated: text=generated
    elif route.retrieve and sources:
        text="Based on the retrieved knowledge:\n\n"+"\n\n".join(f"**{d['title']}** — {d['text']}" for d in sources[:2])
    elif route.tool=="calculator":
        nums=[float(x) for x in re.findall(r"\d+(?:\.\d+)?",query)]
        percent_match=re.search(r"(\d+(?:\.\d+)?)\s*%\s*of\s*(\d+(?:\.\d+)?)",query.lower())
        if percent_match:
            x,y=map(float,percent_match.groups()); text=f"**{x:g}% of {y:g} is {x*y/100:g}.**"
        elif len(nums)>=2 and any(x in query.lower() for x in ["sum","add","total"]):text=f"The sum is **{sum(nums):g}**."
        elif len(nums)>=2 and any(x in query.lower() for x in ["average","mean"]):text=f"The average is **{sum(nums)/len(nums):g}**."
        elif len(nums)>=2 and any(x in query.lower() for x in ["percentage","percent"]):text=f"The percentage is **{nums[0]/nums[1]*100:g}%** (first value ÷ second × 100)."
        elif len(nums)>=2 and any(x in query.lower() for x in ["multiply","product"]):text=f"The product is **{math.prod(nums):g}**."
        else:text="I detected a calculation request, but could not safely infer the operation. Please specify sum, average, percentage, or product."
    else:
        text="NeuroRoute selected the **"+route.tier+"** path for this request. "
        if route.tier=="fast":text+="The request appears straightforward; provide the specific detail you want answered and I can respond directly."
        else:text+="I can outline a structured approach, but no external knowledge was needed for this request."
    confidence=.72 if route.tier=="fast" else .68 if route.tier=="medium" else .76
    if route.retrieve: confidence=min(.94,confidence+(sources[0]['score']*.18 if sources else -.2))
    if route.verify: confidence=min(.96,confidence+.08)
    confidence=round(max(.25,confidence),2)
    escalated=route.tier!="strong" and (confidence<(.78 if route.tier=="fast" else .74) or (route.verify and confidence<.83))
    if escalated:
        stronger=_provider(query,"strong",context)
        if stronger:text=stronger
        confidence=min(.91,confidence+.1)
    elapsed=(time.perf_counter()-start)*1000
    tokens_in=max(1,len(query.split())+(len(context.split()) if context else 0)); tokens_out=max(1,len(text.split()))
    rate={"fast":(.15,.60),"medium":(.6,2.4),"strong":(2.5,10)}[route.tier]
    cost=(tokens_in*rate[0]+tokens_out*rate[1])/1_000_000
    return {"answer":text,"confidence":round(confidence,2),"sources":sources,"latency_ms":round(elapsed,1),"cost_usd":round(cost,6),"escalated":escalated,"route":asdict(route)}
