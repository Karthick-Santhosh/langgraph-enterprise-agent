"""Tools agents can call (plain Python functions; wrap with @tool in LangChain if desired)."""
KNOWLEDGE_BASE={
 "billing":["Check invoice status in billing portal","Verify payment method on file","Refund policy: 30 days"],
 "technical":["Check service status page","Collect logs and error code","Try clearing cache / re-login"],
 "account":["Verify identity before account changes","Check IAM role assignments","Never ask user to share password"],
 "feature_request":["Log request in product backlog","Check roadmap for similar requests"],
 "general":["Acknowledge ticket","Route to correct queue"],
}
def search_knowledge_base(category: str) -> list[str]:
    return KNOWLEDGE_BASE.get(category, KNOWLEDGE_BASE["general"])
def estimate_sla_hours(priority: str) -> int:
    return {"high":4,"medium":24,"low":72}.get(priority,24)
