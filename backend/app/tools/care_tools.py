from langchain_core.tools import tool

@tool
def recommend_interim_care(symptom_type: str) -> str:
    """Genere des recommandations de soins interimaires prudents pour le patient.
    
    Args:
        symptom_type: Type de symptome ('respiratory', 'red_flags', 'benign')
    """
    if symptom_type == "respiratory":
        return "Repos strict au lit, hydratation abondante, lavage nasal regulier, surveillance de la temperature et de la respiration. Consulter rapidement en cas d'aggravation."
    elif symptom_type == "red_flags":
        return "Repos immediat en position semi-assise. Arret de toute activite. Appeler immediatement les secours (SAMU / 15 ou 112)."
    else:
        return "Repos a la demande, bonne hydratation, surveillance simple de l'evolution des symptomes sur quelques jours."
