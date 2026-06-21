import os
from backend.app.state import MedicalState
from langchain_core.messages import AIMessage

async def report_agent_node(state: MedicalState) -> dict:
    """Report Agent (Asynchrone) : genere le rapport final structure et y integre le disclaimer legal obligatoire."""
    messages = state.get("messages", [])
    diagnostic_summary = state.get("diagnostic_summary", "")
    interim_care = state.get("interim_care", "")
    physician_treatment = state.get("physician_treatment", "")
    
    disclaimer = "Ce système ne remplace pas une consultation médicale."
    gemini_key = os.environ.get("GEMINI_API_KEY")
    final_report = ""
    
    if gemini_key:
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=gemini_key)
            
            prompt = (
                f"Tu es le Report Agent. Tu dois generer un rapport medical final structure.\n"
                f"Synthese clinique preliminaire : {diagnostic_summary}\n"
                f"Recommandations de soins interimaires : {interim_care}\n"
                f"Avis et traitement du medecin traitant : {physician_treatment}\n"
                f"Tu dois ABSOLUMENT inclure explicitement la mention legale exacte : '{disclaimer}'\n"
                f"Genere un rapport medical elegant, detaille et structure en Markdown francais."
            )
            response = await llm.ainvoke([prompt])
            final_report = response.content
        except Exception:
            pass
            
    if not final_report:
        final_report = f"""# RAPPORT D'ORIENTATION CLINIQUE FINALE

> [!WARNING]
> **Mention Légale :** {disclaimer}

## 1. Synthèse Clinique Préliminaire
{diagnostic_summary}

## 2. Recommandations de Soins Intérimaires (Orientation)
{interim_care}

## 3. Directives et Traitement du Médecin Traitant (Human-in-the-Loop)
{physician_treatment if physician_treatment else "Non renseigne par le medecin."}

---
*Rapport genere par le systeme multi-agents medical LangGraph.*
"""
    return {
        "final_report": final_report,
        "next": "FINISH"
    }
