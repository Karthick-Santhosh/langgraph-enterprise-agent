"""FastAPI endpoint: POST /triage {"ticket": "..."} """
from fastapi import FastAPI
from pydantic import BaseModel
from .agent import run_workflow
app=FastAPI(title="LangGraph Enterprise Agent", version="1.0.0")
class TicketIn(BaseModel): ticket: str
@app.get("/health")
def health(): return {"status":"ok"}
@app.post("/triage")
def triage(body: TicketIn): return run_workflow(body.ticket)
