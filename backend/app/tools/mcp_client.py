import os
import json
import asyncio

# Le chemin du serveur MCP
server_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "mcp_server", "server.py"))
venv_python = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "backend", "venv", "Scripts", "python.exe"))

async def call_mcp_lookup_symptom(symptom: str) -> dict:
    from mcp import StdioServerParameters, ClientSession
    from mcp.client.stdio import stdio_client

    server_params = StdioServerParameters(
        command=venv_python,
        args=[server_path],
        env=None
    )

    try:
        async with stdio_client(server_params) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                result = await session.call_tool("lookup_symptom_info", arguments={"symptom": symptom})
                if result and result.content:
                    text_content = result.content[0].text
                    return json.loads(text_content)
                return {"error": "Aucun contenu renvoye par l'outil MCP"}
    except Exception as e:
        return {"error": f"Erreur de communication avec le client MCP: {str(e)}"}

async def lookup_symptom_info_async(symptom: str) -> dict:
    """Recherche des informations sur un symptome via le serveur MCP en mode asynchrone."""
    try:
        res = await call_mcp_lookup_symptom(symptom)
        if "error" in res:
            return fallback_lookup(symptom)
        return res
    except Exception:
        return fallback_lookup(symptom)

def fallback_lookup(symptom: str) -> dict:
    symptom_key = symptom.lower()
    data_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "mcp_server", "data", "symptoms.json"))
    try:
        with open(data_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        key = "respiratory"
        if "red" in symptom_key or "drapeau" in symptom_key or "grave" in symptom_key or "urgence" in symptom_key:
            key = "red_flags"
        elif "benin" in symptom_key or "leger" in symptom_key or "bénin" in symptom_key:
            key = "benign"
        return data[key]
    except Exception:
        return {
            "symptom": "fallback",
            "name": "Cas d'urgence par defaut",
            "description": "Erreur d'acces a la base de donnees MCP, affichage des recommandations de securite.",
            "red_flags": ["Toute douleur thoracique", "Toute difficulte respiratoire"],
            "interim_care": "Repos strict, hydratation, surveillance. Si aggravation, appeler le 15.",
            "clinical_synthesis": "Analyse de secours suite a un probleme de base de donnees."
        }
