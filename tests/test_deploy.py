import unittest
import os
import shutil
import tempfile
import sys

# Ajout du répertoire src au chemin de recherche Python
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.deploy import deploy_configs

class TestDeployment(unittest.TestCase):
    """
    Suite de tests pour le script de déploiement.
    
    Fonction testée: deploy_configs() dans src/deploy.py
    
    Objectif du test:
    Vérifier que la fonction deploy_configs() copie correctement les fichiers .cfg
    du répertoire source vers le répertoire cible, en ignorant les fichiers non-.cfg.
    
    Logique du test:
    1. Création de répertoires temporaires (source et destination)
    2. Création de fichiers de test:
       - R1.cfg et R2.cfg (doivent être copiés)
       - readme.txt (ne doit PAS être copié)
    3. Appel de deploy_configs()
    4. Vérification que:
       - Les fichiers .cfg sont copiés
       - Les fichiers non-.cfg sont ignorés
       - Le nombre de fichiers copiés est correct
    
    Résultat attendu:
    - R1.cfg et R2.cfg présents dans le répertoire cible
    - readme.txt absent du répertoire cible
    - Fonction retourne 2 (nombre de fichiers copiés)
    """

    def setUp(self):
        """
        Préparation avant chaque test.
        Crée des répertoires source et destination temporaires pour les tests.
        """
        self.test_dir = tempfile.mkdtemp()
        self.source_dir = os.path.join(self.test_dir, "output")
        self.target_dir = os.path.join(self.test_dir, "gns3_project")
        
        os.makedirs(self.source_dir)
        os.makedirs(self.target_dir)

        # Création de fichiers .cfg factices dans le répertoire source
        with open(os.path.join(self.source_dir, "R1.cfg"), "w") as f:
            f.write("hostname R1")
        with open(os.path.join(self.source_dir, "R2.cfg"), "w") as f:
            f.write("hostname R2")
        
        # Création d'un fichier non-cfg (doit être ignoré par la fonction)
        with open(os.path.join(self.source_dir, "readme.txt"), "w") as f:
            f.write("info")

    def tearDown(self):
        """
        Nettoyage après chaque test.
        Supprime les répertoires temporaires créés pour les tests.
        """
        shutil.rmtree(self.test_dir)

    def test_deploy_configs(self):
        """
        Test: Vérifie que les fichiers sont correctement copiés.
        
        Données fournies:
        - source_dir: Répertoire contenant R1.cfg, R2.cfg, readme.txt
        - target_dir: Répertoire de destination (vide au départ)
        
        Fonction testée: deploy_configs(source_dir, target_dir)
        
        Résultat attendu:
        - count = 2 (deux fichiers .cfg copiés)
        - R1.cfg et R2.cfg existent dans target_dir
        - readme.txt n'existe PAS dans target_dir
        """
        # Exécution du déploiement
        count = deploy_configs(self.source_dir, self.target_dir)

        # Vérification du nombre de fichiers copiés (devrait être 2 fichiers .cfg)
        self.assertEqual(count, 2)

        # Vérification que les fichiers .cfg existent dans la destination
        self.assertTrue(os.path.exists(os.path.join(self.target_dir, "R1.cfg")))
        self.assertTrue(os.path.exists(os.path.join(self.target_dir, "R2.cfg")))
        
        # Vérification que readme.txt n'a PAS été copié
        self.assertFalse(os.path.exists(os.path.join(self.target_dir, "readme.txt")))

    def test_invalid_dirs(self):
        """
        Test: Vérifie la gestion des répertoires inexistants.
        
        Données fournies:
        - source_dir: "non_existent_source" (répertoire qui n'existe pas)
        - target_dir: Répertoire valide
        
        Fonction testée: deploy_configs("non_existent_source", target_dir)
        
        Résultat attendu:
        - count = 0 (aucun fichier copié car le répertoire source n'existe pas)
        - La fonction doit gérer l'erreur gracieusement sans planter
        """
        count = deploy_configs("non_existent_source", self.target_dir)
        self.assertEqual(count, 0)

if __name__ == "__main__":
    unittest.main()
