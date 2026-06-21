from backend.app.state import MedicalState
from langchain_core.messages import AIMessage

def physician_review_node(state: MedicalState) -> dict:
    """Etape Human-in-the-Loop du medecin traitant.
    
    Cette etape s'execute apres l'interruption du graphe.
    Elle recupere les directives therapeutiques et conseils saisis par le medecin.
    """
    treatment = state.get("physician_treatment", "")
    new_messages = []
    
    if treatment:
        new_messages.append(AIMessage(content=f"Directives du medecin traitant : {treatment}"))
        
    return {
        "messages": new_messages,
        "next": "report_agent"
    }
