# Système Multi-Agents Médical d'Orientation Clinique avec LangGraph

Ce projet est une application multi-agents basée sur **LangGraph** et **LangChain** simulant un workflow d'orientation clinique préliminaire. L'application intègre des agents autonomes orchestrés par un Superviseur, une base de connaissances accessible via **MCP (Model Context Protocol)**, et un mécanisme d'interruption humaine (**Human-in-the-Loop**) représentant la validation du médecin traitant. Le tout est exposé via une API **FastAPI** et connecté à une interface utilisateur moderne développée en **React**.

---

## ⚠️ Mention Légale Importante
**Ce système est un exercice académique. Il ne s'agit pas d'un dispositif médical et il ne fournit pas de diagnostic définitif. Le système propose une orientation clinique préliminaire et des recommandations de soins intérimaires. Il contient la mention obligatoire : « Ce système ne remplace pas une consultation médicale. »**

---

## 📁 Architecture du Projet

Le projet respecte l'architecture logicielle recommandée :

```text
medical_multi_agent/
├── backend/
│   ├── app/
│   │   ├── nodes/
│   │   │   ├── supervisor.py         # Superviseur orchestrateur
│   │   │   ├── diagnostic_agent.py   # Agent de questionnement et synthèse
│   │   │   ├── physician_review.py   # Validation médecin (Human-in-the-Loop)
│   │   │   └── report_agent.py       # Génération du rapport structuré
│   │   ├── tools/
│   │   │   ├── patient_tools.py      # Outil de dialogue patient (ask_patient)
│   │   │   ├── care_tools.py         # Outil de conseils (recommend_interim_care)
│   │   │   └── mcp_client.py         # Client MCP stdio vers le serveur
│   │   ├── state.py                  # Schéma de l'état partagé (MedicalState)
│   │   ├── graph.py                  # Définition et compilation du graphe LangGraph
│   │   └── api.py                    # Serveur FastAPI (Endpoints REST)
│   ├── langgraph.json                # Fichier de configuration LangGraph Studio
│   ├── requirements.txt              # Dépendances Python
│   └── test_api.py                   # Script de tests automatisés
├── mcp_server/
│   ├── server.py                     # Serveur MCP (exposant lookup_symptom_info)
│   └── data/
│       └── symptoms.json             # Base de connaissances locale des symptômes
└── frontend/
    ├── src/
    │   ├── App.jsx                   # Application React (4 écrans dynamiques)
    │   ├── index.css                 # Charte graphique Premium (Teal, Amber, Emerald, Dark theme)
    │   └── main.jsx
    └── package.json                  # Dépendances React & Vite
```

---

## 🚀 Installation & Exécution rapide

### 1. Prérequis
- Python 3.10+ (le projet a été validé sous Python 3.14)
- Node.js (v18+) & npm

### 2. Configuration & Lancement du Backend
Ouvrez un terminal dans le répertoire `backend/` :

```bash
# 1. Création et activation de l'environnement virtuel
python -m venv venv
# Sur Windows (PowerShell) :
.\venv\Scripts\Activate.ps1
# Sur macOS/Linux :
source venv/bin/activate

# 2. Installation des dépendances
pip install -r requirements.txt

# 3. (Optionnel) Définir la clé d'API Gemini pour activer le mode LLM réel
# Par défaut, sans clé API, le système tourne en "Mock Mode" avec des règles d'IA locales de simulation
# $env:GEMINI_API_KEY="votre_cle_api"

# 4. Lancer le serveur FastAPI
uvicorn app.api:app --host 127.0.0.1 --port 8000 --reload
```

L'API FastAPI sera accessible sur : `http://localhost:8000`.

### 3. Exécuter les tests automatisés
Avec le serveur FastAPI en cours d'exécution dans un terminal, ouvrez un autre terminal dans le dossier `backend` et lancez :
```bash
.\venv\Scripts\python test_api.py
```
Le script valide automatiquement les 3 scénarios requis (Syndrome respiratoire simple, Cas avec Red Flags, Cas Bénin), confirmant l'exécution des 5 questions, de la synthèse clinique via MCP, de l'interruption médecin et de la génération du rapport final.

### 4. Configuration & Lancement du Frontend
Ouvrez un terminal dans le répertoire `frontend/` :

```bash
# 1. Installer les modules npm
npm install

# 2. Lancer le serveur de développement Vite
npm run dev
```

L'application Web s'ouvrira sur `http://localhost:5173`.

---

## 🩺 Utilisation de l'Interface Utilisateur (4 Écrans)

1. **Écran 1 (Saisie Initiale) :** Sélectionnez un cas préconfiguré (Respiratory, Red Flags, Benign) ou tapez vos propres symptômes, puis cliquez sur "Commencer la Consultation".
2. **Écran 2 (Dialogue Patient) :** Le **Diagnostic Agent** vous pose successivement **5 questions**. Répondez dans le chat pour faire progresser la consultation.
3. **Écran 3 (Validation Médecin - HITL) :** Le système interrompt le workflow. L'écran affiche la synthèse clinique et la recommandation de soins issues du serveur **MCP**. En tant que médecin, saisissez vos prescriptions/directives finales puis validez.
4. **Écran 4 (Rapport Clinique) :** Affiche le rapport médical formaté avec la mention légale légale obligatoire, et offre une option d'impression/export PDF.

---

## 🎨 Intégration LangGraph Studio

Le fichier `backend/langgraph.json` permet de charger le projet directement dans **LangGraph Studio** pour visualiser les transitions entre nœuds et inspecter les états de la mémoire en direct.
