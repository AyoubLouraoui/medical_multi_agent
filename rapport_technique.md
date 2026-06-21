# Rapport Technique : Système Multi-Agents Médical avec LangGraph

**Auteur :** Groupe Étudiant / Concepteur
**Destinataire :** Pr. Mohamed YOUSSFI
**Date :** 21 Juin 2026

---

## 1. Introduction & Contexte du Projet
Ce projet consiste en la réalisation d'un système multi-agents simulant un workflow d'orientation clinique préliminaire. L'objectif principal est de modéliser un parcours de soins structuré combinant la collecte automatisée d'informations patients, une pré-analyse clinique enrichie par un serveur de connaissances, une validation obligatoire (Human-in-the-loop) par le médecin traitant, et la génération d'un rapport structuré final.

---

## 2. Choix d'Architecture Globale
Le système s'articule autour de trois composants principaux :
1. **Un Backend LangGraph (Python/FastAPI) :** Il gère le graphe d'état partagé (`MedicalState`), exécute les différents agents de manière asynchrone, et expose une API REST.
2. **Un Serveur MCP (Model Context Protocol) :** Agit comme une base de connaissances décentralisée, exposant un outil standardisé de recherche de symptômes et de règles cliniques.
3. **Un Frontend React (Vite/CSS3) :** Interface utilisateur fluide conçue sous forme de tableau de bord moderne, gérant l'affichage en temps réel du dialogue, de la validation du médecin et du rapport.

---

## 3. Modélisation du Graphe Multi-Agents (LangGraph)
Nous avons implémenté un graphe d'état orienté et persistant en utilisant `StateGraph` de LangGraph. 

```mermaid
graph TD
    START([START]) --> Supervisor[Supervisor]
    Supervisor -->|next == 'diagnostic_agent'| DiagnosticAgent[Diagnostic Agent]
    Supervisor -->|next == 'physician_review'| PhysicianReview[Physician Review]
    Supervisor -->|next == 'report_agent'| ReportAgent[Report Agent]
    Supervisor -->|next == 'FINISH'| END([END])
    
    DiagnosticAgent -->|ask_patient / recommend_interim_care| Supervisor
    PhysicianReview --> Supervisor
    ReportAgent --> Supervisor
```

### Rôles des Agents :
*   **Supervisor (Superviseur) :** Orchestrateur central. Il inspecte l'état partagé du graphe (nombre de questions posées, présence de la synthèse clinique, avis du médecin) et détermine dynamiquement la prochaine étape.
*   **Diagnostic Agent (Agent de Diagnostic) :** Gère la phase d'interaction patient. Il pose 5 questions successives à l'aide de l'outil `ask_patient`. Sur la 5ème réponse, il interroge le serveur MCP pour récupérer la synthèse clinique correspondante et émet des recommandations de soins intérimaires via `recommend_interim_care`.
*   **Physician Review (Validation Humaine) :** Étape représentative du médecin traitant. Le graphe est configuré pour s'interrompre *avant* ce nœud.
*   **Report Agent (Générateur de Rapport) :** Met en forme le rapport structuré final au format Markdown et y intègre obligatoirement la mention d'éthique réglementaire.

---

## 4. Intégration de la validation humaine (Human-in-the-Loop)
Pour garantir la sécurité et la conformité éthique de l'application, nous avons mis en œuvre la fonctionnalité de persistance et d'interruption native de LangGraph via un `MemorySaver` (Checkpointer) :
1. **Interruption Patient :** Le graphe s'interrompt systématiquement *après* l'exécution du `diagnostic_agent` lors de la phase de questionnement pour permettre au patient de formuler sa réponse.
2. **Interruption Médecin (HITL obligatoire) :** Le graphe s'interrompt *avant* l'exécution du nœud `physician_review`. À cette étape, l'exécution s'arrête, la synthèse clinique préliminaire et les soins intérimaires sont exposés au médecin. Le médecin saisit ensuite ses consignes qui mettent à jour l'état partagé avant de reprendre l'exécution pour générer le rapport.

---

## 5. Serveur MCP (Model Context Protocol)
Nous avons implémenté un serveur MCP conforme aux spécifications du protocole standard d'Anthropic/Google, écrit en Python avec la bibliothèque `mcp`. 
*   **Outil exposé :** `lookup_symptom_info(symptom: str)`
*   **Fonctionnement :** Le serveur charge un fichier `symptoms.json` contenant la base de données clinique de référence (détails, drapeaux rouges, soins intérimaires, pré-analyse). Le client MCP (`mcp_client.py`) se connecte en local via `stdio` (entrées/sorties standards) et communique avec le serveur sous forme de requêtes JSON-RPC 2.0.
*   **Robustesse :** En cas d'indisponibilité ou d'erreur de communication avec le serveur MCP, un mécanisme de secours (*fallback*) local est automatiquement déclenché pour garantir le fonctionnement ininterrompu du backend.

---

## 6. Endpoints FastAPI & Cycle de Vie REST
FastAPI a été configuré avec des fonctions asynchrones (`async/await`) pour s'interfacer parfaitement avec la nature asynchrone de LangGraph (`ainvoke`, `aget_state`, `aupdate_state`) :
*   `POST /sessions/start` : Crée une session clinique unique (`thread_id`).
*   `POST /consultation/start` : Reçoit les symptômes initiaux et lance le graphe.
*   `POST /consultation/resume` : Reçoit soit la réponse du patient (ce qui fait avancer la boucle de questions), soit la validation finale du médecin (ce qui débloque la génération du rapport).
*   `GET /consultation/{thread_id}` : Renvoie l'état courant formaté pour l'interface.
*   `GET /consultation/{thread_id}/report` : Extrait le rapport final.

---

## 7. Conception de l'Interface Utilisateur (React)
L'interface utilisateur a été conçue pour offrir un rendu premium, fluide et hautement interactif :
*   **Esthétique Moderne :** Utilisation d'un thème sombre avec des accents de couleurs spécifiques (bleu/cyan pour la navigation générale, orange ambre pour l'interruption médecin et vert émeraude pour la réussite et le rapport clinique final).
*   **Glassmorphism :** Effets de transparence et flous d'arrière-plan sur les cartes pour un look ultra-premium.
*   **Écrans dynamiques :** Onboarding intuitif avec cas de test préconfigurés (Respiratory, Red Flags, Benign), console de chat pour les Q&A, portail sécurisé pour le médecin (HITL), et mise en page optimisée pour l'impression du rapport final.

---

## 8. Validation par Tests Automatisés
Le script `test_api.py` valide la conformité des 3 cas cliniques décrits dans le cahier des charges :
1.  **Cas 1 (Syndrome respiratoire simple) :** Pose 5 questions cliniques de base, émet des conseils d'hydratation, intègre les directives du médecin (paracétamol) et émet le rapport.
2.  **Cas 2 (Cas avec Red Flags - Douleur thoracique) :** Détecte la gravité clinique urgente, affiche des consignes d'alerte immédiate (repos assis, appel du SAMU), intègre la validation du médecin (transfert d'urgence) et émet le rapport.
3.  **Cas 3 (Cas Bénin - Égratignure/Piqûre) :** Identifie l'absence de gravité, propose des conseils de surveillance de base, intègre la validation du médecin (crème apaisante) et émet le rapport.
