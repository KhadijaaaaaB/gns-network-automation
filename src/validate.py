import json
import os
import sys

try:
    from jsonschema import validate, ValidationError
except ImportError:
    # Si l'importation échoue (ImportError), on prévient l'utilisateur.
    print("Erreur : La bibliothèque 'jsonschema' n'est pas installée.")
    print("Veuillez l'installer avec la commande : pip install jsonschema")
    sys.exit(1) # On arrête le programme avec un code d'erreur.


def validate_intent(intent_path="intent/network.json", schema_path="intent/schema.json"):
    """
    Fonction principale pour valider le fichier d'intention réseau (JSON) par rapport à un schéma défini.
    
    Cette fonction agit comme un gardien : elle vérifie que les données fournies respectent 
    les règles (types, champs obligatoires) avant de laisser le programme continuer.

    Entrées (Inputs):
        - intent_path (str): Le chemin absolu ou relatif vers le fichier JSON contenant les données du réseau.
                             Par défaut : "intent/network.json"
        - schema_path (str): Le chemin vers le fichier de règles (Schema) JSON.
                             Par défaut : "intent/schema.json"

    Sorties (Outputs):
        - bool: Retourne True si la validation est réussie.
        - Lève (Raise) une exception 'ValidationError' ou 'FileNotFoundError' si ça échoue.
    """
    
    # Vérification de l'existence des fichiers
    if not os.path.exists(intent_path):
        raise FileNotFoundError(f"Fichier d'intention introuvable : {intent_path}")
    
    if not os.path.exists(schema_path):
        raise FileNotFoundError(f"Fichier de schéma introuvable : {schema_path}")

    # Chargement des fichiers JSON
    with open(intent_path, "r") as f:
        intent_data = json.load(f)

    with open(schema_path, "r") as f:
        schema_data = json.load(f)

    # Validation proprement dite
    try:
        validate(instance=intent_data, schema=schema_data)
        print(f"[OK] Validation reussie")
        return True
        
    except ValidationError as e:
        print("-" * 30)
        print(f"ERROR: {e.message}") # What happened
        print(f"LOCATION: {' -> '.join(str(p) for p in e.absolute_path)}") # Where it happened
        print(f"EXPECTED: {e.validator}") # Which rule was broken
        print("-" * 30)
        raise e

if __name__ == "__main__":
    # On regarde si l'utilisateur a donné un fichier spécifique en argument, sinon on prend le fichier de test
    target_file = sys.argv[1] if len(sys.argv) > 1 else "intent/network.json"
    
    try:
        validate_intent(target_file)
    except Exception:
        # En cas d'erreur quelconque, on quitte avec un code d'erreur (1)
        sys.exit(1)
