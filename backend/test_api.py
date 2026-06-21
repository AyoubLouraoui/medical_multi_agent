import time
import requests
import json

API_BASE = "http://localhost:8000"

SCENARIOS = {
    "respiratory": {
        "symptoms": "Bonjour, j'ai une toux sèche depuis deux jours, le nez qui coule et un léger mal de gorge.",
        "answers": [
            "Depuis 2 jours.",
            "Non, pas de fievre pour le moment.",
            "Oui, je me sens un peu fatigue.",
            "Non, je respire normalement au repos.",
            "Mon conjoint a aussi un leger rhume."
        ],
        "physician_treatment": "Repos pendant 2 jours. Hydratation abondante. Paracetamol 1g en cas de douleur ou fievre."
    },
    "red_flags": {
        "symptoms": "Bonjour, j'ai une douleur très forte à la poitrine depuis ce matin. J'ai aussi du mal à respirer et je me sens très fatigué.",
        "answers": [
            "La douleur est a 8 sur 10.",
            "Oui, ca lance un peu vers le bras gauche et le cou.",
            "Oui, j'ai du mal a reprendre mon souffle meme assis.",
            "Oui, je me sens moite et j'ai des nausees.",
            "Non, pas d'antecedents connus."
        ],
        "physician_treatment": "TRANSFERT IMMEDIAT AUX URGENCES CARDIOVASCULAIRES. Appel du SAMU (15) effectue."
    },
    "benign": {
        "symptoms": "Bonjour, j'ai une petite égratignure sur le bras et une piqûre de moustique qui me gratte légèrement.",
        "answers": [
            "Sur l'avant-bras droit.",
            "C'est juste un peu rouge autour du moustique, pas chaud.",
            "Juste une legere demangeaison.",
            "Oui, j'ai lave a l'eau et au savon.",
            "Oui, fait il y a 3 ans."
        ],
        "physician_treatment": "Desinfection locale. Application de creme apaisante pour la piqure de moustique. Autosurveillance."
    }
}

def run_test_scenario(name, config):
    print(f"\n==================================================")
    print(f"Lancement du test pour le cas : {name.upper()}")
    print(f"==================================================")
    
    # 1. Start Session
    res = requests.post(f"{API_BASE}/sessions/start")
    res.raise_for_status()
    thread_id = res.json()["thread_id"]
    print(f"[OK] Session creee. Thread ID : {thread_id}")
    
    # 2. Start Consultation
    res = requests.post(
        f"{API_BASE}/consultation/start",
        json={"thread_id": thread_id, "symptoms": config["symptoms"]}
    )
    res.raise_for_status()
    state = res.json()
    print(f"[OK] Consultation lancee.")
    print(f"Question 1 : {state['next_question']}")
    
    # 3. Answer 5 Questions
    for i in range(5):
        answer = config["answers"][i]
        print(f"Reponse patient : {answer}")
        
        res = requests.post(
            f"{API_BASE}/consultation/resume",
            json={"thread_id": thread_id, "patient_answer": answer}
        )
        res.raise_for_status()
        state = res.json()
        
        if i < 4:
            print(f"Question {i+2} : {state['next_question']}")
        else:
            print(f"[OK] 5 questions terminees.")
            
    # 4. Verify Clinical Synthesis & Interim Care
    print(f"\n--- Etape de pre-analyse ---")
    print(f"Statut actuel : {state['status']}")
    print(f"Synthese clinique preliminaire : {state['diagnostic_summary']}")
    print(f"Recommandations de soins interimaires : {state['interim_care']}")
    
    assert state["status"] == "waiting_physician", "Le statut devrait etre 'waiting_physician'"
    assert state["diagnostic_summary"] != "", "La synthese clinique ne devrait pas etre vide"
    assert state["interim_care"] != "", "Les recommandations interimaires ne devraient pas etre vides"
    
    # 5. Physician Review
    print(f"\n--- Etape validation medecin ---")
    print(f"Prescription medecin : {config['physician_treatment']}")
    
    res = requests.post(
        f"{API_BASE}/consultation/resume",
        json={"thread_id": thread_id, "physician_treatment": config["physician_treatment"]}
    )
    res.raise_for_status()
    state = res.json()
    
    print(f"Nouveau Statut : {state['status']}")
    assert state["status"] == "completed", "Le statut devrait etre 'completed'"
    
    # 6. Retrieve Final Report
    print(f"\n--- Etape rapport final ---")
    res = requests.get(f"{API_BASE}/consultation/{thread_id}/report")
    res.raise_for_status()
    report = res.json()["final_report"]
    print("Contenu du rapport final :")
    print(report)
    
    assert "Ce système ne remplace pas une consultation médicale." in report, "Le disclaimer legal obligatoire doit etre present dans le rapport"
    print(f"\n[SUCCES] Le cas {name} a ete valide avec succes !")

if __name__ == "__main__":
    print("Demarrage de la suite de tests automatisée...")
    try:
        # Test the three cases
        for name, config in SCENARIOS.items():
            run_test_scenario(name, config)
        print("\n==================================================")
        print("TOUS LES TESTS ONT REUSSI AVEC SUCCES !")
        print("==================================================")
    except Exception as e:
        print(f"\n[ERREUR] Echec d'un test : {str(e)}")
        print("Assurez-vous que l'API FastAPI tourne sur http://localhost:8000")
