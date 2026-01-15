import unittest
import os
import json
import sys

# Ajout du chemin parent pour pouvoir importer les modules de 'src'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.validate import validate_intent
from jsonschema import ValidationError

class TestNetworkValidation(unittest.TestCase):
    """
    Suite de tests unitaires pour la fonction de validation.
    
    Fonction testée: validate_intent() dans src/validate.py
    
    Objectif du test:
    Vérifier que la fonction validate_intent() valide correctement les fichiers JSON
    selon un schéma défini, en détectant les erreurs de format et de type.
    
    Logique du test:
    1. Création de fichiers JSON temporaires (schéma, données valides, données invalides)
    2. Test de validation réussie avec des données valides
    3. Test de validation échouée avec des données invalides (type incorrect)
    4. Test de gestion des fichiers manquants
    
    Résultat attendu:
    - Validation réussie: retourne True
    - Validation échouée: lève ValidationError
    - Fichier manquant: lève FileNotFoundError
    """

    def setUp(self):
        """
        Préparation avant CHAQUE test.
        Cette méthode s'exécute automatiquement avant chaque fonction de test.
        Crée des fichiers JSON temporaires pour tester différents scénarios.
        """
        self.schema_file = "temp_schema.json"
        self.valid_intent_file = "temp_valid_intent.json"
        self.invalid_intent_file = "temp_invalid_intent.json"

        # 1. Création d'un schéma simple pour le test
        schema_content = {
            "type": "object",
            "properties": {
                "hostname": {"type": "string"},
                "id": {"type": "integer"}
            },
            "required": ["hostname", "id"]
        }
        with open(self.schema_file, "w") as f:
            json.dump(schema_content, f)

        # 2. Création d'un fichier d'intention VALIDE (respecte le schéma)
        valid_content = {
            "hostname": "Router1",
            "id": 1
        }
        with open(self.valid_intent_file, "w") as f:
            json.dump(valid_content, f)

        # 3. Création d'un fichier d'intention INVALIDE (l'id est une chaîne au lieu d'un entier)
        invalid_content = {
            "hostname": "Router1",
            "id": "UN"  # Erreur ici : attendu entier, reçu chaîne
        }
        with open(self.invalid_intent_file, "w") as f:
            json.dump(invalid_content, f)

    def tearDown(self):
        """
        Nettoyage après CHAQUE test.
        Cette méthode s'exécute automatiquement après chaque test pour supprimer les fichiers temporaires.
        Cela garantit que les tests n'interfèrent pas entre eux.
        """
        if os.path.exists(self.schema_file):
            os.remove(self.schema_file)
        if os.path.exists(self.valid_intent_file):
            os.remove(self.valid_intent_file)
        if os.path.exists(self.invalid_intent_file):
            os.remove(self.invalid_intent_file)

    def test_validation_success(self):
        """
        Test: Vérifie que la validation réussit pour un fichier correct.
        
        Données fournies:
        - valid_intent_file: Fichier JSON avec {"hostname": "Router1", "id": 1}
        - schema_file: Schéma qui exige hostname (string) et id (integer)
        
        Fonction testée: validate_intent(valid_intent_file, schema_file)
        
        Résultat attendu:
        - Retourne True (validation réussie)
        - Aucune exception levée
        """
        result = validate_intent(self.valid_intent_file, self.schema_file)
        self.assertTrue(result, "La validation devrait retourner True pour un fichier valide.")

    def test_validation_failure_type_mismatch(self):
        """
        Test: Vérifie que la validation échoue (lève une exception) pour un type incorrect.
        
        Données fournies:
        - invalid_intent_file: Fichier JSON avec {"hostname": "Router1", "id": "UN"}
          (id est une chaîne au lieu d'un entier)
        - schema_file: Schéma qui exige id (integer)
        
        Fonction testée: validate_intent(invalid_intent_file, schema_file)
        
        Résultat attendu:
        - Lève ValidationError (le type de "id" ne correspond pas au schéma)
        """
        # On s'attend à ce que l'appel de la fonction lève une ValidationError
        with self.assertRaises(ValidationError):
            validate_intent(self.invalid_intent_file, self.schema_file)

    def test_file_not_found(self):
        """
        Test: Vérifie que la fonction gère correctement les fichiers manquants.
        
        Données fournies:
        - "fichier_qui_n_existe_pas.json": Fichier qui n'existe pas
        - schema_file: Schéma valide
        
        Fonction testée: validate_intent("fichier_qui_n_existe_pas.json", schema_file)
        
        Résultat attendu:
        - Lève FileNotFoundError (le fichier d'intention n'existe pas)
        """
        with self.assertRaises(FileNotFoundError):
            validate_intent("fichier_qui_n_existe_pas.json", self.schema_file)

if __name__ == "__main__":
    # Lance tous les tests définis dans la classe
    unittest.main()
