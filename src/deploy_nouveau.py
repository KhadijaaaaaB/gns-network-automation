# Ce fichier est une nouvelle fonctionnalité ajoutée pour le déploiement automatique
# des fichiers de configuration vers le répertoire du projet GNS3.

import os
import shutil
import sys
import argparse
import re
import time
from datetime import datetime


def find_project_root(given_path):
    """
    Fonction:
    Trouve automatiquement le répertoire racine du projet GNS3.
    
    Entrées:
    - given_path (str): Chemin fourni par l'utilisateur
    
    Sorties:
    - str: Chemin du répertoire racine du projet GNS3, ou None si non trouvé
    """
    if not given_path or not os.path.exists(given_path):
        return None
    
    current = os.path.abspath(given_path)
    
    if os.path.exists(os.path.join(current, "project-files", "dynamips")):
        return current
    
    for _ in range(10):
        parent = os.path.dirname(current)
        if parent == current:
            break
        if os.path.exists(os.path.join(parent, "project-files", "dynamips")):
            return parent
        current = parent
    
    return None


def find_router_uuid_mapping(project_dir):
    """
    Fonction:
    Trouve le mapping entre les hostnames (R1, R2, etc.) et les UUIDs des routeurs GNS3.
    
    Entrées:
    - project_dir (str): Chemin du répertoire racine du projet GNS3
    
    Sorties:
    - dict: Dictionnaire {hostname: (uuid, node_id)}
    """
    dynamips_dir = os.path.join(project_dir, "project-files", "dynamips")
    
    if not os.path.exists(dynamips_dir):
        print(f"Erreur : Le répertoire dynamips n'existe pas : {dynamips_dir}")
        return {}
    
    mapping = {}
    
    for uuid_folder in os.listdir(dynamips_dir):
        uuid_path = os.path.join(dynamips_dir, uuid_folder)
        if not os.path.isdir(uuid_path):
            continue
        
        configs_dir = os.path.join(uuid_path, "configs")
        if not os.path.exists(configs_dir):
            continue
        
        for config_file in os.listdir(configs_dir):
            if not config_file.endswith("_startup-config.cfg"):
                continue
            
            match = re.match(r"i(\d+)_startup-config\.cfg", config_file)
            if not match:
                continue
            
            node_id = f"i{match.group(1)}"
            config_path = os.path.join(configs_dir, config_file)
            
            with open(config_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
                hostname_match = re.search(r"hostname\s+(\w+)", content)
                if hostname_match:
                    mapping[hostname_match.group(1)] = (uuid_folder, node_id)
    
    return mapping


def deploy_configs(source_dir="output", target_dir=None, create_backup=True):
    """
    Fonction:
    Copie les fichiers de configuration générés (.cfg) du répertoire de sortie vers le répertoire du projet GNS3.
    
    Logique d'implémentation:
    1. Validation des entrées : Vérifie que les répertoires existent
    2. Découverte des routeurs : Trouve le mapping hostname -> UUID via find_router_uuid_mapping()
    3. Création de sauvegarde : Si create_backup=True, crée un dossier backup avec timestamp
    4. Copie des fichiers : Pour chaque fichier R{num}.cfg, trouve le UUID correspondant et copie vers le bon emplacement
    5. Vérification : Vérifie que le fichier copié contient les configurations essentielles
    
    Entrées:
    - source_dir (str): Chemin du dossier contenant les configurations générées (par défaut "output")
    - target_dir (str): Chemin du dossier racine du projet GNS3 (obligatoire)
    - create_backup (bool): Si True, crée un dossier de sauvegarde avant de copier
    
    Sorties:
    - int: Nombre de fichiers déployés (copiés) avec succès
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

    project_root = find_project_root(target_dir)
    if not project_root:
        print(f"Erreur : Impossible de trouver le répertoire racine du projet GNS3 à partir de : {target_dir}")
        return 0
    
    if project_root != target_dir:
        print(f"Chemin détecté automatiquement : {project_root}")
    
    router_mapping = find_router_uuid_mapping(project_root)
    if not router_mapping:
        print("Erreur : Aucun routeur GNS3 trouvé dans le projet.")
        return 0
    
    print(f"Trouvé {len(router_mapping)} routeur(s): {', '.join(router_mapping.keys())}")
    
    if create_backup:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = os.path.join(project_root, "project-files", "dynamips", f"backup_{timestamp}")
        os.makedirs(backup_dir, exist_ok=True)
    else:
        backup_dir = None
    
    dynamips_dir = os.path.join(project_root, "project-files", "dynamips")
    count = 0
    
    print(f"Deploying from {source_dir} to {project_root}...")
    print(f"Déploiement de {source_dir} vers {project_root}...")
    
    for filename in os.listdir(source_dir):
        if not filename.endswith(".cfg"):
            continue
        
        # Support both formats: R1.cfg and R1_config.cfg
        hostname_match = re.match(r"([Rr]\d+)(?:_config)?\.cfg", filename)
        if not hostname_match or hostname_match.group(1) not in router_mapping:
            continue
        
        hostname = hostname_match.group(1)
        uuid_folder, node_id = router_mapping[hostname]
        configs_dir = os.path.join(dynamips_dir, uuid_folder, "configs")
        target_file = os.path.join(configs_dir, f"{node_id}_startup-config.cfg")
        
        if not os.path.exists(configs_dir):
            continue
        
        src_file = os.path.join(source_dir, filename)
        
        with open(src_file, "r", encoding="utf-8", errors="ignore") as f:
            src_content = f.read()
        
        # Vérifier le format du router-id pour OSPF
        if "ipv6 router ospf" in src_content:
            router_id_match = re.search(r"router-id\s+(\S+)", src_content)
            if router_id_match and not re.match(r"^\d+\.\d+\.\d+\.\d+$", router_id_match.group(1)):
                print(f"  [ERREUR] Format de router-id incorrect dans {src_file}")
                continue
        
        if create_backup and os.path.exists(target_file):
            backup_file = os.path.join(backup_dir, f"{hostname}_{node_id}_startup-config.cfg")
            shutil.copy2(target_file, backup_file)
        
        # Supprimer l'ancien fichier (avec retry en cas de verrouillage)
        if os.path.exists(target_file):
            for attempt in range(3):
                if os.path.exists(target_file):
                    try:
                        os.remove(target_file)
                    except PermissionError:
                        if attempt < 2:
                            time.sleep(0.5)
                        else:
                            print(f"  [ERREUR] Impossible de supprimer {target_file} (routeur peut-être en cours d'exécution)")
                            break
        
        # Écrire le nouveau fichier
        with open(target_file, "w", encoding="utf-8", errors="ignore") as f:
            f.write(src_content)
            f.flush()
            os.fsync(f.fileno())
        
        # Vérifier le contenu
        with open(target_file, "r", encoding="utf-8", errors="ignore") as f:
            target_content = f.read()
        
        has_hostname = f"hostname {hostname}" in target_content
        has_ipv6_unicast = "ipv6 unicast-routing" in target_content
        has_bgp_or_igp = "router bgp" in target_content or "ipv6 router ospf" in target_content or "ipv6 router rip" in target_content
        
        ospf_router_id_correct = True
        if "ipv6 router ospf" in target_content:
            router_id_match = re.search(r"router-id\s+(\S+)", target_content)
            if router_id_match and not re.match(r"^\d+\.\d+\.\d+\.\d+$", router_id_match.group(1)):
                ospf_router_id_correct = False
        
        if has_hostname and has_ipv6_unicast and has_bgp_or_igp and ospf_router_id_correct:
            print(f"  [OK] {filename} -> {node_id}_startup-config.cfg ({hostname})")
            count += 1
        else:
            print(f"  [ERREUR] Contenu invalide dans {target_file}")

    print(f"Successfully deployed {count} files.")
    print(f"Succès : {count} fichiers déployés.")
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Deploy config files to GNS3 project.")
    parser.add_argument("target_dir", help="Path to the GNS3 project root directory (e.g., projects/BGP_Peering)")
    parser.add_argument("--source-dir", "-s", type=str, help="Path to source directory containing .cfg files (default: auto-detect)")
    parser.add_argument("--no-backup", action="store_true", help="Disable backup creation")
    
    args = parser.parse_args()
    
    # Auto-detect source_dir if not provided
    if not args.source_dir:
        # Try relative to script location first
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(script_dir)  # Go up one level from src/
        possible_outputs = [
            os.path.join(project_root, "output"),  # ../output (project root) - MOST LIKELY
            os.path.join(script_dir, "output"),  # src/output
            "output"  # current directory
        ]
        for output_path in possible_outputs:
            if os.path.exists(output_path) and os.path.isdir(output_path):
                args.source_dir = os.path.abspath(output_path)  # Use absolute path
                print(f"Auto-detected output directory: {args.source_dir}")
                break
        else:
            args.source_dir = os.path.join(project_root, "output")  # default to project root
            print(f"Warning: Using default output directory: {args.source_dir}")
    
    deploy_configs(source_dir=args.source_dir, target_dir=args.target_dir, create_backup=not args.no_backup)
