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
    # On importe aussi find_project_root et find_router_mapping pour
    # pouvoir adapter automatiquement le choix du dossier source
    from deploy import deploy_configs, find_project_root, find_router_mapping
except ImportError:
    print("[Erreur] Impossible d'importer le module deploy, verifiez que src/deploy.py existe")
    sys.exit(1)


def find_output_dir():
    """Trouve automatiquement un dossier 'output' contenant les fichiers .cfg"""
    project_root = script_dir

    possible_paths = [
        os.path.join(project_root, "output"),
        os.path.join(src_dir, "output"),
        "output",
    ]

    for path in possible_paths:
        abs_path = os.path.abspath(path)
        if os.path.isdir(abs_path):
            return abs_path

    return os.path.join(project_root, "output")


def find_best_source_dir(target_dir: str) -> str:
    """
    Choisit automatiquement le meilleur dossier source en fonction
    du nombre de routeurs dans le projet GNS3.

    - Si le projet contient 14 routeurs ou plus ET qu'un dossier
      'output_complex' (ou 'outputcomplexe') existe, on l'utilise.
    - Sinon, on retombe sur le comportement historique: dossier 'output'.
    """
    # D'abord essayer de retrouver la racine du projet GNS3
    project_root = find_project_root(target_dir)

    router_count = 0
    if project_root:
        try:
            mapping = find_router_mapping(project_root)
            router_count = len(mapping)
        except Exception:
            # En cas de problème de lecture, on garde router_count = 0
            router_count = 0

    # Listes de candidats pour les différents dossiers possibles
    complex_candidates = [
        os.path.join(script_dir, "output_complex"),
        os.path.join(script_dir, "outputcomplexe"),
        os.path.join(project_root, "output_complex") if project_root else None,
        os.path.join(project_root, "outputcomplexe") if project_root else None,
    ]

    simple_candidates = [
        os.path.join(script_dir, "output"),
        os.path.join(project_root, "output") if project_root else None,
        "output",
    ]

    # Si on a un "gros" projet (>=14 routeurs), on essaie d'abord
    # les dossiers complexes, puis on retombe sur la logique standard.
    if router_count >= 14:
        for path in complex_candidates:
            if path and os.path.isdir(path):
                return os.path.abspath(path)

    # Sinon (ou si aucun dossier complexe n'existe), on reste sur output
    for path in simple_candidates:
        if path and os.path.isdir(os.path.abspath(path)):
            return os.path.abspath(path)

    # Dernier recours: ancien comportement
    return find_output_dir()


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
    
    # Choix intelligent du dossier source en fonction du projet cible
    source_dir = find_best_source_dir(target_dir)
    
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

