# [FICHIER ENTIER MODIFIÉ] Ce fichier est une nouvelle fonctionnalité ajoutée pour le déploiement automatique
# des fichiers de configuration vers le répertoire du projet GNS3.

import os
import shutil
import sys
import argparse

def deploy_configs(source_dir="output", target_dir=None):
    """
    Fonction:
    Copie les fichiers de configuration générés (.cfg) du répertoire de sortie vers le répertoire du projet GNS3. C'est la dernière étape du processus d'automatisation, appelée "déploiement".

    Logique d'implémentation:
    1. Validation des entrées : Vérifie d'abord si le répertoire cible est fourni et si les répertoires source et cible existent. Sinon, imprime une erreur et retourne 0.
    2. Parcours des fichiers : Utilise os.listdir() pour obtenir tous les fichiers du répertoire source.
    3. Filtrage et copie : Vérifie si le suffixe du fichier est ".cfg". Si oui, construit le chemin complet et utilise shutil.copy2() (qui préserve les métadonnées) pour le copier vers le répertoire cible.
    4. Statistiques et retour : Compte le nombre de fichiers copiés avec succès et retourne ce nombre pour confirmation.

    Entrées:
    - source_dir (str): Chemin du dossier contenant les configurations générées (par défaut "output").
    - target_dir (str): Chemin du dossier cible du projet GNS3 (obligatoire).

    Sorties:
    - int: Nombre de fichiers déployés (copiés) avec succès.
    """
    if not target_dir:
        print("Error: Target directory is required.")
        print("Erreur : Le répertoire de destination est requis.")
        return 0

    if not os.path.exists(source_dir):
        print(f"Error: Source directory '{source_dir}' does not exist.")
        print(f"Erreur : Le répertoire source '{source_dir}' n'existe pas.")
        return 0

    if not os.path.exists(target_dir):
        print(f"Error: Target directory '{target_dir}' does not exist.")
        print(f"Erreur : Le répertoire de destination '{target_dir}' n'existe pas.")
        return 0

    count = 0
    print(f"Deploying from {source_dir} to {target_dir}...")
    print(f"Déploiement de {source_dir} vers {target_dir}...")

    try:
        for filename in os.listdir(source_dir):
            if filename.endswith(".cfg"):
                src_file = os.path.join(source_dir, filename)
                dst_file = os.path.join(target_dir, filename)
                
                shutil.copy2(src_file, dst_file)
                print(f" [OK] {filename}")
                count += 1
    except Exception as e:
        print(f"Error during deployment: {e}")
        print(f"Erreur lors du déploiement : {e}")
        raise e

    print(f"Successfully deployed {count} files.")
    print(f"Succès : {count} fichiers déployés.")
    return count

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Deploy config files to GNS3.")
    parser.add_argument("target_dir", help="Path to the GNS3 project directory (containing individual router folders or root)")
    
    args = parser.parse_args()
    
    deploy_configs(target_dir=args.target_dir)
