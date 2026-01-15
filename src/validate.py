import json
import os
import sys

# Essayons d'importer la bibliothèque 'jsonschema'.
# C'est une bibliothèque externe, donc elle pourrait ne pas être installée.
# Le bloc 'try...except' est un filet de sécurité.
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
    # L'instruction 'with open(...) as f' est un gestionnaire de contexte.
    # Elle ouvre le fichier, met son contenu dans 'f', et surtout, elle FERME 
    # automatiquement le fichier à la fin du bloc, même s'il y a une erreur.
    with open(intent_path, "r") as f:
        intent_data = json.load(f)

    with open(schema_path, "r") as f:
        schema_data = json.load(f)

    # Validation proprement dite
    try:
        # La fonction validate() compare les données (intent_data) aux règles (schema_data).
        validate(instance=intent_data, schema=schema_data)
        print(f"[OK] Validation reussie pour le fichier : {intent_path}")
        return True
        
    except ValidationError as e:
        # Si les données ne respectent pas le schéma, une erreur est capturée ici.
        print(f"[ERREUR] Echec de la validation pour : {intent_path}")
        print(f"Message d'erreur : {e.message}")
        # On affiche le chemin précis où se trouve l'erreur dans le JSON (ex: autonomous_systems -> AS_X)
        print(f"Chemin de l'erreur : {' -> '.join(str(p) for p in e.path)}")
        # On relance l'erreur pour que le programme appelant sache qu'il y a eu un problème
        raise e

if __name__ == "__main__":
    # Ce bloc ne s'exécute que si on lance ce fichier directement (python src/validate.py)
    # Si on l'importe comme module, ce bloc est ignoré.
    
    # On regarde si l'utilisateur a donné un fichier spécifique en argument, sinon on prend le fichier de test
    target_file = sys.argv[1] if len(sys.argv) > 1 else "intent/intent_test.json"
    
    try:
        validate_intent(target_file)
    except Exception as e:
        # En cas d'erreur quelconque, on quitte avec un code d'erreur (1)
        sys.exit(1)
