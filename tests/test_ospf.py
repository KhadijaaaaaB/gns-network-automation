import unittest
import os
import sys

# Ajout du répertoire src au chemin de recherche Python
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(root_dir)
sys.path.append(os.path.join(root_dir, "src"))

from src.generator import generate_router_data

class TestOSPFCost(unittest.TestCase):
    """
    Suite de tests pour l'automatisation du coût OSPF.
    
    Fonction testée: generate_router_data() dans src/generator.py
    
    Objectif du test:
    Vérifier que la fonction generate_router_data() extrait correctement le champ "ospf_cost"
    des données d'intention JSON et l'inclut dans le dictionnaire d'interface généré.
    
    Logique du test:
    1. Création de données d'intention simulées (mock data) avec deux interfaces:
       - Interface 1: contient "ospf_cost": 100
       - Interface 2: ne contient PAS "ospf_cost"
    2. Appel de generate_router_data() avec ces données
    3. Vérification que:
       - L'interface 1 contient bien "ospf_cost": 100
       - L'interface 2 ne contient PAS "ospf_cost" (ou la valeur est None)
    
    Résultat attendu:
    - Interface 1: {"name": "Gi0/0", "ospf_cost": 100, ...}
    - Interface 2: {"name": "Gi0/1", ...} (sans "ospf_cost")
    """

    def test_ospf_cost_extraction(self):
        """
        Test: Vérifie que ospf_cost est correctement extrait des données d'intention.
        
        Données fournies:
        - mock_intent: Dictionnaire simulant un fichier JSON d'intention réseau
          - Contient un AS "AS_Test" avec un routeur R1
          - R1 a deux interfaces:
            * Gi0/0 avec "ospf_cost": 100
            * Gi0/1 sans "ospf_cost"
        
        Fonction testée: generate_router_data(mock_intent, "AS_Test")
        
        Résultat attendu:
        - interfaces[0] doit contenir "ospf_cost": 100
        - interfaces[1] ne doit PAS contenir "ospf_cost" (ou valeur None)
        """
        
        # 1. Création des données d'intention simulées
        mock_intent = {
            "autonomous_systems": {
                "AS_Test": {
                    "as_number": 65001,
                    "igp": "OSPF",
                    "address_plan": {
                        "loopback_base": "FC00::",
                        "physical_base": "2001::"
                    },
                    "routers": [
                        {
                            "hostname": "R1",
                            "interfaces": [
                                {
                                    "name": "Gi0/0", 
                                    "neighbor": "R2",
                                    "ospf_cost": 100  # Cible du test: ce champ doit être extrait
                                },
                                {
                                    "name": "Gi0/1",
                                    "neighbor": "R3"
                                    # Pas de coût spécifié: ce champ ne doit PAS être présent
                                }
                            ]
                        }
                    ]
                }
            }
        }

        # 2. Exécution de la fonction à tester
        routers_data = generate_router_data(mock_intent, "AS_Test")
        r1_data = routers_data[0]

        # 3. Vérifications (assertions)
        interfaces = r1_data["interfaces"]
        
        # Interface 0: Doit avoir cost 100
        self.assertEqual(interfaces[0]["name"], "Gi0/0")
        self.assertIn("ospf_cost", interfaces[0])
        self.assertEqual(interfaces[0]["ospf_cost"], 100)

        # Interface 1: Ne doit PAS avoir cost (ou None)
        self.assertEqual(interfaces[1]["name"], "Gi0/1")
        self.assertTrue("ospf_cost" not in interfaces[1] or interfaces[1]["ospf_cost"] is None)

if __name__ == "__main__":
    unittest.main()
