"""LLM abstraction: FakeLLM (default, no API key) + optional real providers."""
from __future__ import annotations
import os, re

class FakeLLM:
    """Deterministic rule-based 'LLM' so the project runs/tests with no API key.
    Swap with a real model via LLM_PROVIDER=openai|ollama (see README)."""
    name="fake"
    def classify(self, text: str) -> dict:
        t=text.lower()
        category="general"
        for cat, keys in {
            "billing":["invoice","payment","refund","charged","billing"],
            "technical":["error","crash","bug","login","password","not working","500"],
            "account":["account","profile","permission","access","role","iam"],
            "feature_request":["feature","would be nice","add support","request"],
        }.items():
            if any(k in t for k in keys): category=cat; break
        priority="high" if any(k in t for k in ["urgent","down","outage","cannot login","can't login","security","data loss"]) else ("low" if category=="feature_request" else "medium")
        sentiment="negative" if any(k in t for k in ["angry","frustrated","terrible","worst"]) else "neutral"
        return {"category":category,"priority":priority,"sentiment":sentiment,"confidence":0.92 if category!="general" else 0.55}
    def draft_reply(self, ticket: str, category: str, findings: list[str]) -> str:
        steps="; ".join(findings) if findings else "our team is reviewing it"
        return f"Thanks for reporting this {category} issue. We found: {steps}. We will update you shortly."
    def review(self, draft: str) -> dict:
        ok=len(draft)>30 and "password" not in draft.lower().split("share")[-1]
        return {"approved":bool(ok),"notes":"Tone and safety checks passed." if ok else "Draft too short or unsafe."}

def get_llm():
    provider=os.getenv("LLM_PROVIDER","fake").lower()
    if provider=="fake": return FakeLLM()
    # Real providers are optional extras; imported lazily so tests never need keys.
    if provider=="openai":
        from langchain_openai import ChatOpenAI  # type: ignore
        return ChatOpenAI(model=os.getenv("OPENAI_MODEL","gpt-4o-mini"), temperature=0)
    if provider=="ollama":
        from langchain_ollama import ChatOllama  # type: ignore
        return ChatOllama(model=os.getenv("OLLAMA_MODEL","llama3.1"), temperature=0)
    raise ValueError(f"Unknown LLM_PROVIDER={provider}")
