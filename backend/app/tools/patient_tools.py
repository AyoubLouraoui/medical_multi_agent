from langchain_core.tools import tool

@tool
def ask_patient(question: str) -> str:
    """Pose une question au patient pour recueillir plus de details sur ses symptomes.
    
    Args:
        question: La question clinique a poser au patient.
    """
    return f"Question posee au patient : {question}"
