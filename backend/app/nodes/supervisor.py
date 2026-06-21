from backend.app.state import MedicalState

def supervisor_node(state: MedicalState) -> dict:
    """Orchestre le workflow et decide du prochain agent a executer.
    
    Cette logique est deterministe pour assurer le respect strict du workflow minimal attendu :
    1. Diagnostic Agent (jusqu'a 5 questions et production de la synthese)
    2. Physician Review (Human-in-the-loop du medecin traitant)
    3. Report Agent (production du rapport final structure)
    """
    question_count = state.get("question_count", 0)
    diagnostic_summary = state.get("diagnostic_summary", "")
    physician_treatment = state.get("physician_treatment", "")
    final_report = state.get("final_report", "")
    
    if question_count < 5:
        # Phase de questionnement
        next_agent = "diagnostic_agent"
    elif not diagnostic_summary:
        # Phase de synthese (diagnostic agent s'execute une derniere fois pour generer la synthese)
        next_agent = "diagnostic_agent"
    elif not physician_treatment:
        # Etape Human-in-the-loop medecin
        next_agent = "physician_review"
    elif not final_report:
        # Etape generation du rapport structure
        next_agent = "report_agent"
    else:
        next_agent = "FINISH"
        
    return {"next": next_agent}
