import os
import json
from langchain_core.messages import AIMessage, HumanMessage
from backend.app.state import MedicalState
from backend.app.tools.mcp_client import lookup_symptom_info_async
from backend.app.tools.patient_tools import ask_patient
from backend.app.tools.care_tools import recommend_interim_care

# Templates de questions pour le Mock Mode
MOCK_QUESTIONS = {
    "respiratory": [
        "Depuis combien de jours avez-vous ces symptomes ?",
        "Avez-vous de la fievre ? Si oui, a quelle temperature ?",
        "Ressentez-vous une fatigue generale ou des courbatures ?",
        "Avez-vous des difficultes a respirer au repos ou a l'effort ?",
        "Y a-t-il d'autres membres de votre entourage qui presentent les memes symptomes ?"
    ],
    "red_flags": [
        "Pouvez-vous decrire l'intensite de la douleur a la poitrine sur une echelle de 1 a 10 ?",
        "La douleur irradie-t-elle vers le bras gauche, le cou ou la machoire ?",
        "L'essoufflement apparait-il meme lorsque vous etes assis ou allonge ?",
        "Ressentez-vous des vertiges, des sueurs froides ou des nausees ?",
        "Avez-vous des antecedents de problemes cardiaques ou d'hypertension ?"
    ],
    "benign": [
        "Ou se situe exactement l'egratignure ou la piqure ?",
        "Y a-t-il des rougeurs, un gonflement ou de la chaleur autour de la zone ?",
        "Ressentez-vous des demangeaisons ou une douleur legere ?",
        "Avez-vous nettoye ou desinfecte la zone apres l'evenement ?",
        "Votre vaccin contre le tetanos est-il a jour ?"
    ]
}

def detect_scenario(initial_symptoms: str) -> str:
    symptom_lower = initial_symptoms.lower()
    if any(k in symptom_lower for k in ["poitrine", "oppression", "red_flag", "coeur", "cardiaque"]):
        return "red_flags"
    elif any(k in symptom_lower for k in ["toux", "rhume", "gorge", "respiratoire", "nez"]):
        return "respiratory"
    else:
        return "benign"

async def diagnostic_agent_node(state: MedicalState) -> dict:
    """Diagnostic Agent (Asynchrone) : pose 5 questions successives, pre-analyse et synthese."""
    messages = state.get("messages", [])
    question_count = state.get("question_count", 0)
    
    # Extraire les symptomes initiaux
    initial_case = ""
    for msg in messages:
        if isinstance(msg, HumanMessage) or (hasattr(msg, "type") and msg.type == "human"):
            initial_case = msg.content
            break
            
    scenario = detect_scenario(initial_case)
    gemini_key = os.environ.get("GEMINI_API_KEY")
    
    # 1. Phase de questionnement
    if question_count < 5:
        question = ""
        if gemini_key:
            try:
                from langchain_google_genai import ChatGoogleGenerativeAI
                llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=gemini_key)
                
                prompt = (
                    f"Tu es le Diagnostic Agent. Tu dois poser 5 questions successives au patient pour affiner son orientation clinique.\n"
                    f"Cas initial : {initial_case}\n"
                    f"Historique des messages : {messages}\n"
                    f"Nombre de questions deja posees : {question_count}\n"
                    f"Pose la question numero {question_count + 1} de maniere claire, precise et professionnelle en francais."
                )
                response = await llm.ainvoke([prompt])
                question = response.content
            except Exception:
                question = MOCK_QUESTIONS[scenario][question_count]
        else:
            question = MOCK_QUESTIONS[scenario][question_count]
            
        # Simuler l'appel de l'outil ask_patient
        tool_msg = ask_patient.invoke({"question": question})
        
        new_messages = [AIMessage(content=question)]
        return {
            "messages": new_messages,
            "question_count": question_count + 1,
            "next": "diagnostic_agent"
        }
        
    # 2. Phase de pre-analyse et de synthese clinique
    else:
        # Appel ASYNCHRONE de l'outil MCP
        mcp_data = await lookup_symptom_info_async(scenario)
        
        diagnostic_summary = ""
        interim_care = ""
        
        if gemini_key:
            try:
                from langchain_google_genai import ChatGoogleGenerativeAI
                llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=gemini_key)
                
                prompt_synthesis = (
                    f"Tu es le Diagnostic Agent. Tu viens de finir les 5 questions avec le patient.\n"
                    f"Cas initial : {initial_case}\n"
                    f"Echanges complets : {messages}\n"
                    f"Donnees cliniques de reference issues du serveur MCP : {mcp_data}\n"
                    f"Genere une synthese clinique preliminaire detaillee en francais."
                )
                response_synthesis = await llm.ainvoke([prompt_synthesis])
                diagnostic_summary = response_synthesis.content
                
                prompt_care = (
                    f"Genere des recommandations de soins interimaires prudents pour ce patient en te basant sur :\n"
                    f"Synthese : {diagnostic_summary}\n"
                    f"Conseils de reference MCP : {mcp_data}\n"
                    f"Rappelle que ces recommandations ne remplacent pas l'avis d'un medecin."
                )
                response_care = await llm.ainvoke([prompt_care])
                interim_care = response_care.content
            except Exception:
                pass
                
        if not diagnostic_summary:
            diagnostic_summary = mcp_data.get("clinical_synthesis", "Synthese clinique preliminaire non disponible.")
        if not interim_care:
            interim_care = recommend_interim_care.invoke({"symptom_type": scenario})
            
        return {
            "diagnostic_summary": diagnostic_summary,
            "interim_care": interim_care,
            "next": "physician_review"
        }
