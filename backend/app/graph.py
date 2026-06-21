from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, START, END
from backend.app.state import MedicalState
from backend.app.nodes.supervisor import supervisor_node
from backend.app.nodes.diagnostic_agent import diagnostic_agent_node
from backend.app.nodes.physician_review import physician_review_node
from backend.app.nodes.report_agent import report_agent_node

# Creation du graphe d'etat
builder = StateGraph(MedicalState)

# Ajout des noeuds
builder.add_node("supervisor", supervisor_node)
builder.add_node("diagnostic_agent", diagnostic_agent_node)
builder.add_node("physician_review", physician_review_node)
builder.add_node("report_agent", report_agent_node)

# Configuration de la transition initiale
builder.add_edge(START, "supervisor")

def route_next(state: MedicalState):
    """Fonction de routage pour le superviseur."""
    next_step = state.get("next")
    if next_step == "diagnostic_agent":
        return "diagnostic_agent"
    elif next_step == "physician_review":
        return "physician_review"
    elif next_step == "report_agent":
        return "report_agent"
    else:
        return "END"

builder.add_conditional_edges(
    "supervisor",
    route_next,
    {
        "diagnostic_agent": "diagnostic_agent",
        "physician_review": "physician_review",
        "report_agent": "report_agent",
        "END": END
    }
)

# Retour systematique vers le superviseur apres chaque action d'agent
builder.add_edge("diagnostic_agent", "supervisor")
builder.add_edge("physician_review", "supervisor")
builder.add_edge("report_agent", "supervisor")

# Compilation du graphe avec checkpointer pour la persistance et l'interruption
memory = MemorySaver()
graph = builder.compile(
    checkpointer=memory,
    interrupt_after=["diagnostic_agent"],
    interrupt_before=["physician_review"]
)
