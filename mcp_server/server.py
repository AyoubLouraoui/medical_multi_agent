from mcp.server.fastmcp import FastMCP
import json
import os

mcp = FastMCP("MedicalSymptomServer")

@mcp.tool()
def lookup_symptom_info(symptom: str) -> str:
    """Lookup medical information, red flags, and interim care recommendations for a given symptom.
    
    Args:
        symptom: The symptom key (e.g., 'respiratory', 'red_flags', 'benign')
    """
    data_path = os.path.join(os.path.dirname(__file__), "data", "symptoms.json")
    try:
        with open(data_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        symptom_key = symptom.lower()
        key = None
        if "respirat" in symptom_key or "toux" in symptom_key or "rhume" in symptom_key:
            key = "respiratory"
        elif "red" in symptom_key or "drapeau" in symptom_key or "grave" in symptom_key or "urgence" in symptom_key:
            key = "red_flags"
        elif "benin" in symptom_key or "leger" in symptom_key or "bénin" in symptom_key:
            key = "benign"
        else:
            if symptom_key in data:
                key = symptom_key
            else:
                # Default to matching by checking values
                for k, v in data.items():
                    if symptom_key in v.get("name", "").lower() or symptom_key in v.get("description", "").lower():
                        key = k
                        break
        
        if not key:
            return json.dumps({
                "error": f"Symptome '{symptom}' non trouve. Essayez 'respiratory', 'red_flags', ou 'benign'."
            }, indent=2, ensure_ascii=False)
            
        return json.dumps(data[key], indent=2, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": f"Erreur d'acces a la base de donnees: {str(e)}"}, indent=2)

if __name__ == "__main__":
    mcp.run()
