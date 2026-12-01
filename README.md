# NeuroRoute - Adaptive Inference Router

A hackathon-ready prototype for SpectoV SNH-AI-02. It estimates request complexity, builds a task-specific execution plan, conditionally retrieves knowledge, chooses a small/medium/strong model tier, verifies risky/uncertain answers, and records confidence, latency and estimated cost.

## Run locally (VS Code)
1. Install Python 3.10+.
2. Open this folder in VS Code and create a terminal.
3. `python -m venv .venv`
4. Windows PowerShell: `.venv\\Scripts\\Activate.ps1` (cmd: `.venv\\Scripts\\activate.bat`).
5. `pip install -r requirements.txt`
6. `streamlit run app.py`
7. Optional real generation: copy `.env.example` to `.env`, add an OpenAI-compatible API key/base URL and model names. The local demo works without a key.

## Demo flow
Try Easy, RAG, and High-risk presets. Inspect each generated route graph, then adjust risk/latency budget and compare the adaptive route with the fixed Strong+RAG+Verifier baseline. Add a TXT/MD document to see retrieval evidence when needed. The Easy preset calculates 18% of 250 using the calculator tool.

## Architecture
Input -> Complexity estimator -> dynamic model/tool graph -> execution -> confidence check -> escalation/termination. Components include a fast heuristic responder, lexical RAG retrieval, optional provider-backed model tiers, calculator, verifier gate and confidence gate. Cost is estimated from configurable sample rates and approximate token counts; latency is measured wall-clock time.

## Deploy
Push to GitHub, then create a Streamlit Community Cloud app from `app.py`. Configure dependencies from `requirements.txt` and add provider values from `.env.example` in app secrets. Never commit `.env` or API keys. Other container hosts can run `streamlit run app.py --server.address 0.0.0.0 --server.port $PORT`.

## Limitations
This is a transparent prototype, not production-grade self-optimization. Complexity and confidence heuristics need calibration; local retrieval is lexical; cost rates are illustrative; external model behavior and latency vary. The benchmark's relative compute units are a proxy, not measured savings. Evaluate on a labeled prompt set and real provider metrics before making performance claims.

Official challenge: [SpectoV AI track](https://snh.hiringspectov.com/tracks/ai/) (SNH-AI-02).
