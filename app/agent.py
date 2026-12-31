"""LangGraph multi-agent support-ticket triage workflow.

Graph: supervisor -> researcher -> analyst -> reviewer -> (human approval if needed) -> END
State is a TypedDict passed between nodes; each node returns a partial state update.
Runs with FakeLLM by default (no API key). If langgraph is installed, build_graph()
returns a real compiled StateGraph; otherwise run_workflow() executes the same nodes
sequentially so tests/demo work anywhere.
"""
from __future__ import annotations
from typing import TypedDict
from .llm import FakeLLM, get_llm
from .tools import search_knowledge_base, estimate_sla_hours

class TicketState(TypedDict, total=False):
    ticket: str
    category: str
    priority: str
    sentiment: str
    confidence: float
    findings: list[str]
    sla_hours: int
    draft_reply: str
    review: dict
    needs_human: bool
    human_reason: str
    route: list[str]

def make_nodes(llm=None):
    llm=llm or FakeLLM()
    def supervisor(state: TicketState) -> TicketState:
        r=llm.classify(state["ticket"]) if hasattr(llm,"classify") else {"category":"general","priority":"medium","sentiment":"neutral","confidence":0.5}
        return {**r,"route":["supervisor"]}
    def researcher(state: TicketState) -> TicketState:
        return {"findings":search_knowledge_base(state.get("category","general")),"route":state.get("route",[])+["researcher"]}
    def analyst(state: TicketState) -> TicketState:
        draft=llm.draft_reply(state["ticket"],state.get("category","general"),state.get("findings",[])) if hasattr(llm,"draft_reply") else "Thanks, we are reviewing your ticket."
        return {"draft_reply":draft,"sla_hours":estimate_sla_hours(state.get("priority","medium")),"route":state.get("route",[])+["analyst"]}
    def reviewer(state: TicketState) -> TicketState:
        review=llm.review(state.get("draft_reply","")) if hasattr(llm,"review") else {"approved":True,"notes":"ok"}
        needs=state.get("priority")=="high" or state.get("confidence",1)<0.7 or not review["approved"]
        reason="High priority / low confidence / review failed: human must approve before sending." if needs else ""
        return {"review":review,"needs_human":needs,"human_reason":reason,"route":state.get("route",[])+["reviewer"]}
    return {"supervisor":supervisor,"researcher":researcher,"analyst":analyst,"reviewer":reviewer}

def build_graph(llm=None):
    """Real LangGraph StateGraph (requires langgraph installed)."""
    from langgraph.graph import StateGraph, END  # type: ignore
    nodes=make_nodes(llm or get_llm())
    g=StateGraph(TicketState)
    for name,fn in nodes.items(): g.add_node(name,fn)
    g.set_entry_point("supervisor")
    g.add_edge("supervisor","researcher"); g.add_edge("researcher","analyst")
    g.add_edge("analyst","reviewer"); g.add_edge("reviewer",END)
    return g.compile()

def run_workflow(ticket: str, llm=None) -> TicketState:
    """Run via LangGraph if available, else sequential fallback (same nodes/logic)."""
    try:
        return build_graph(llm).invoke({"ticket":ticket})  # type: ignore
    except ImportError:
        state: TicketState={"ticket":ticket}
        for fn in make_nodes(llm).values(): state={**state,**fn(state)}
        return state
