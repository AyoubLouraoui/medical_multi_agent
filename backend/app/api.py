import os
import uuid
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain_core.messages import HumanMessage, AIMessage

# To resolve local packages correctly
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from backend.app.graph import graph

app = FastAPI(title="API Multi-Agents Medical", description="API de consultation d'orientation clinique multi-agents")

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class StartConsultationRequest(BaseModel):
    thread_id: str
    symptoms: str

class ResumeConsultationRequest(BaseModel):
    thread_id: str
    patient_answer: Optional[str] = None
    physician_treatment: Optional[str] = None

# Helper functions
def serialize_messages(messages) -> List[Dict[str, str]]:
    serialized = []
    for msg in messages:
        if isinstance(msg, HumanMessage) or (hasattr(msg, "type") and msg.type == "human"):
            role = "patient"
        elif isinstance(msg, AIMessage) or (hasattr(msg, "type") and msg.type == "ai"):
            role = "agent"
        else:
            role = "system"
        
        if hasattr(msg, "content") and msg.content:
            serialized.append({
                "role": role,
                "content": str(msg.content)
            })
    return serialized

async def get_consultation_status(thread_id: str) -> Dict[str, Any]:
    config = {"configurable": {"thread_id": thread_id}}
    state = await graph.aget_state(config)
    
    if not state or not state.values:
        raise HTTPException(status_code=404, detail="Consultation non trouvee ou non initialisee.")
        
    values = state.values
    messages = values.get("messages", [])
    question_count = values.get("question_count", 0)
    diagnostic_summary = values.get("diagnostic_summary", "")
    interim_care = values.get("interim_care", "")
    physician_treatment = values.get("physician_treatment", "")
    final_report = values.get("final_report", "")
    
    # Determine the status of the consultation
    if final_report:
        status = "completed"
    elif question_count >= 5 and diagnostic_summary and not physician_treatment:
        status = "waiting_physician"
    else:
        status = "questioning"
        
    # Get next question if applicable
    next_question = ""
    if status == "questioning" and messages:
        last_msg = messages[-1]
        if isinstance(last_msg, AIMessage) or (hasattr(last_msg, "type") and last_msg.type == "ai"):
            next_question = last_msg.content

    return {
        "thread_id": thread_id,
        "messages": serialize_messages(messages),
        "question_count": question_count,
        "diagnostic_summary": diagnostic_summary,
        "interim_care": interim_care,
        "physician_treatment": physician_treatment,
        "final_report": final_report,
        "status": status,
        "next_question": next_question
    }

@app.post("/sessions/start")
async def start_session():
    """Initialise une nouvelle session de consultation en generant un thread_id unique."""
    thread_id = str(uuid.uuid4())
    return {"thread_id": thread_id}

@app.post("/consultation/start")
async def start_consultation(request: StartConsultationRequest):
    """Demarre la consultation clinique avec les symptomes initiaux du patient."""
    thread_id = request.thread_id
    config = {"configurable": {"thread_id": thread_id}}
    
    try:
        initial_state = {
            "messages": [HumanMessage(content=request.symptoms)],
            "question_count": 0,
            "diagnostic_summary": "",
            "interim_care": "",
            "physician_treatment": "",
            "final_report": ""
        }
        
        # Run graph using async ainvoke
        await graph.ainvoke(initial_state, config)
        
        return await get_consultation_status(thread_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors du demarrage de la consultation : {str(e)}")

@app.post("/consultation/resume")
async def resume_consultation(request: ResumeConsultationRequest):
    """Reprend le workflow suite a une reponse patient ou une validation medecin."""
    thread_id = request.thread_id
    config = {"configurable": {"thread_id": thread_id}}
    
    # Check current state using async aget_state
    state = await graph.aget_state(config)
    if not state or not state.values:
        raise HTTPException(status_code=404, detail="Consultation introuvable.")
        
    values = state.values
    question_count = values.get("question_count", 0)
    diagnostic_summary = values.get("diagnostic_summary", "")
    physician_treatment = values.get("physician_treatment", "")
    
    try:
        # Scenario A: Patient answers a question
        if request.patient_answer:
            if question_count >= 5 and diagnostic_summary:
                raise HTTPException(status_code=400, detail="La phase de questionnement est terminee.")
            
            # Update state asynchronously
            await graph.aupdate_state(config, {"messages": [HumanMessage(content=request.patient_answer)]})
            
            # Resume graph execution asynchronously
            await graph.ainvoke(None, config)
            
            # Check if we completed the 5th question and generated synthesis.
            # If so, the graph will be paused after diagnostic_agent.
            # We want to automatically resume it once to reach the physician_review interrupt point.
            updated_state = await graph.aget_state(config)
            updated_values = updated_state.values
            if updated_values.get("question_count") == 5 and updated_values.get("diagnostic_summary") and not updated_values.get("physician_treatment"):
                # If paused after diagnostic_agent, run once more to go to supervisor and hit physician_review interrupt_before
                await graph.ainvoke(None, config)
                
        # Scenario B: Physician reviews and enters treatment
        elif request.physician_treatment:
            if question_count < 5 or not diagnostic_summary:
                raise HTTPException(status_code=400, detail="La synthese clinique n'est pas encore disponible.")
            
            if physician_treatment:
                raise HTTPException(status_code=400, detail="L'avis du medecin a deja ete enregistre.")
                
            # Update state with physician review inputs asynchronously
            await graph.aupdate_state(config, {"physician_treatment": request.physician_treatment})
            
            # Resume execution (will run physician_review -> report_agent -> END)
            await graph.ainvoke(None, config)
            
        else:
            raise HTTPException(status_code=400, detail="Veuillez fournir une reponse patient ou un avis medecin.")
            
        return await get_consultation_status(thread_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur de reprise de la consultation : {str(e)}")

@app.get("/consultation/{thread_id}")
async def get_consultation(thread_id: str):
    """Recupere l'etat complet de la consultation pour le thread_id donne."""
    return await get_consultation_status(thread_id)

@app.get("/consultation/{thread_id}/report")
async def get_report(thread_id: str):
    """Retourne uniquement le rapport final structure s'il est disponible."""
    status = await get_consultation_status(thread_id)
    if not status["final_report"]:
        raise HTTPException(status_code=400, detail="Le rapport final n'est pas encore disponible.")
    return {"final_report": status["final_report"]}
