#!/usr/bin/env python3
"""
Script de déploiement GNS3 - Mode glisser-déposer (Multi-plateforme)
Déploie automatiquement les fichiers .cfg du dossier output vers le projet GNS3.

Usage:
    Windows: Glisser le dossier du projet GNS3 sur ce fichier
    Linux/Mac: python deploy_dragdrop.py <chemin_vers_projet_GNS3>
"""

import sys
import os

# Ajouter le dossier src au chemin pour importer le module deploy
script_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(script_dir, "src")
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

try:
    from deploy import deploy_configs
except ImportError:
    print("[Erreur] Impossible d'importer le module deploy, verifiez que src/deploy.py existe")
    sys.exit(1)


def find_output_dir():
    """Trouve automatiquement le dossier output contenant les fichiers .cfg"""
    project_root = script_dir
    
    possible_paths = [
        os.path.join(project_root, "output"),
        os.path.join(src_dir, "output"),
        "output"
    ]
    
    for path in possible_paths:
        abs_path = os.path.abspath(path)
        if os.path.isdir(abs_path):
            return abs_path
    
    return os.path.join(project_root, "output")


def main():
    """Fonction principale: traite le glisser-déposer ou les arguments en ligne de commande"""
    print("\n" + "=" * 50)
    print("Outil de deploiement GNS3 - Mode glisser-deposer")
    print("=" * 50 + "\n")
    
    if len(sys.argv) < 2:
        print("[Erreur] Veuillez fournir le chemin du dossier du projet GNS3")
        print("\nUtilisation:")
        print("  Windows: Glisser le dossier du projet GNS3 sur ce fichier")
        print("  Linux/Mac: python deploy_dragdrop.py <chemin_vers_projet_GNS3>")
        sys.exit(1)
    
    target_dir = sys.argv[1]
    
    if not os.path.exists(target_dir):
        print(f"[Erreur] Le dossier cible n'existe pas: {target_dir}")
        sys.exit(1)
    
    if not os.path.isdir(target_dir):
        print(f"[Erreur] Le chemin cible n'est pas un dossier: {target_dir}")
        sys.exit(1)
    
    source_dir = find_output_dir()
    
    print(f"Dossier du projet cible: {target_dir}")
    print(f"Dossier source des configs: {source_dir}")
    print()
    
    if not os.path.exists(source_dir):
        print(f"[Avertissement] Le dossier source n'existe pas: {source_dir}")
        print("Veuillez d'abord executer main.py pour generer les fichiers de configuration")
        sys.exit(1)
    
    try:
        count = deploy_configs(source_dir, target_dir, create_backup=True)
        
        if count > 0:
            print("\n" + "=" * 50)
            print(f"Deploiement reussi ! {count} fichier(s) deploye(s)")
            print("=" * 50)
        else:
            print("\n" + "=" * 50)
            print("Aucun fichier de configuration trouve pour le deploiement")
            print("=" * 50)
            sys.exit(1)
            
    except Exception as e:
        print(f"\n[Erreur] Exception lors du deploiement: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
