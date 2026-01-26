#!/usr/bin/env python3
"""Outil de déploiement de configuration GNS3."""

import os
import shutil
import argparse
import re
from datetime import datetime


def find_project_root(path):
    """Trouver la racine d'un projet GNS3 à partir d'un chemin."""
    current = os.path.abspath(path)
    
    # Vérifier jusqu'à 10 répertoires parents
    for _ in range(10):
        if os.path.exists(os.path.join(current, "project-files", "dynamips")):
            return current
        parent = os.path.dirname(current)
        if parent == current:
            break
        current = parent
    return None


def find_router_mapping(project_dir):
    """Construire le mapping {hostname: (uuid_folder, node_id)} pour un projet GNS3."""
    dynamips_dir = os.path.join(project_dir, "project-files", "dynamips")
    mapping = {}
    
    for uuid_folder in os.listdir(dynamips_dir):
        configs_dir = os.path.join(dynamips_dir, uuid_folder, "configs")
        if not os.path.isdir(configs_dir):
            continue
            
        for config_file in os.listdir(configs_dir):
            match = re.match(r"i(\d+)_startup-config\.cfg", config_file)
            if match:
                config_path = os.path.join(configs_dir, config_file)
                with open(config_path, "r", encoding="utf-8", errors="ignore") as f:
                    hostname_match = re.search(r"hostname\s+(\w+)", f.read())
                    if hostname_match:
                        mapping[hostname_match.group(1)] = (uuid_folder, f"i{match.group(1)}")
    
    return mapping


def fix_config(content, hostname):
    """Appliquer les corrections nécessaires à la configuration d'un routeur."""
    
    # Correction 1: Supprimer update-source invalide pour eBGP
    # Cisco IOS ne supporte pas 'neighbor X update-source GigabitEthernet1/0' pour eBGP
    content = re.sub(
        r'\s+neighbor\s+\S+\s+update-source\s+(GigabitEthernet|FastEthernet)\d+/\d+\s*\n',
        '',
        content
    )
    
    # Correction 2: Unifier les adresses des liens eBGP au même sous-réseau
    # Problème: R3 utilise 2001:1:3:4::1, R4 utilise 2001:2:3:4::2 (préfixes différents!)
    # Solution: Forcer tous les liens eBGP à utiliser le préfixe 2001:1:
    replacements = {
        '2001:2:3:4::': '2001:1:3:4::',  # Lien R3-R4
        '2001:2:4:7::': '2001:1:4:7::',  # Lien R4-R7
        '2001:3:4:7::': '2001:1:4:7::'   # Lien R7-R4
    }
    for old, new in replacements.items():
        content = content.replace(old, new)
    
    # Corrections 3 & 4: Ajouter les commandes redistribute et network à BGP
    if 'address-family ipv6' in content:
        lines = content.split('\n')
        fixed = []
        in_af = False
        
        for line in lines:
            fixed.append(line)
            
            if 'address-family ipv6' in line:
                in_af = True
            elif 'exit-address-family' in line and in_af:
                in_af = False
                # Insérer les commandes avant exit-address-family
                fixed.pop()
                
                # Ajouter la commande redistribute pour l'IGP (RIP ou OSPF)
                # Note: RIPng requiert le nom du processus (ex: 'AS_X', 'AS_Z')
                rip_match = re.search(r'ipv6 router rip\s+(\S+)', content)
                if rip_match and f'redistribute rip {rip_match.group(1)}' not in content:
                    fixed.append(f' redistribute rip {rip_match.group(1)}')
                elif 'ipv6 router ospf' in content and 'redistribute ospf 1' not in content:
                    fixed.append(' redistribute ospf 1')
                
                # Ajouter la commande network pour annoncer le loopback
                # Utiliser 'network' est plus fiable que 'redistribute connected'
                loopback_match = re.search(r'ipv6 address (FC00:0:0:\d+::1)/128', content)
                if loopback_match:
                    network_cmd = f' network {loopback_match.group(1)}/128'
                    if network_cmd not in content:
                        fixed.append(network_cmd)
                
                fixed.append(line)
        
        content = '\n'.join(fixed)
    
    return content


def deploy_configs(source_dir, target_dir, create_backup=True):
    """Déployer les fichiers de configuration générés vers un projet GNS3."""
    
    # Valider les répertoires
    if not os.path.exists(source_dir):
        print(f"Erreur: Répertoire source '{source_dir}' introuvable")
        return 0
    
    project_root = find_project_root(target_dir)
    if not project_root:
        print(f"Erreur: Projet GNS3 introuvable à '{target_dir}'")
        return 0
    
    # Trouver le mapping des routeurs
    router_mapping = find_router_mapping(project_root)
    if not router_mapping:
        print("Erreur: Aucun routeur trouvé dans le projet")
        return 0
    
    print(f"Trouvé {len(router_mapping)} routeur(s): {', '.join(router_mapping.keys())}")
    
    # Créer une sauvegarde si demandé
    if create_backup:
        backup_dir = os.path.join(
            project_root, "project-files", "dynamips",
            f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        )
        os.makedirs(backup_dir, exist_ok=True)
    
    # Déployer chaque configuration
    count = 0
    dynamips_dir = os.path.join(project_root, "project-files", "dynamips")
    
    for filename in os.listdir(source_dir):
        match = re.match(r"([Rr]\d+)(?:_config)?\.cfg", filename)
        if not match or match.group(1) not in router_mapping:
            continue
        
        hostname = match.group(1)
        uuid_folder, node_id = router_mapping[hostname]
        
        src_file = os.path.join(source_dir, filename)
        target_file = os.path.join(dynamips_dir, uuid_folder, "configs", f"{node_id}_startup-config.cfg")
        
        # Lire et corriger la configuration
        with open(src_file, "r", encoding="utf-8", errors="ignore") as f:
            content = fix_config(f.read(), hostname)
        
        # Sauvegarder la config existante
        if create_backup and os.path.exists(target_file):
            shutil.copy2(target_file, os.path.join(backup_dir, f"{hostname}_{node_id}_startup-config.cfg"))
        
        # Écrire la nouvelle configuration
        with open(target_file, "w", encoding="utf-8", errors="ignore") as f:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        
        print(f"  [OK] {filename} -> {hostname}")
        count += 1
    
    print(f"\n{count} fichier(s) déployé(s) avec succès")
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Déployer les fichiers de config vers le projet GNS3")
    parser.add_argument("target_dir", help="Répertoire du projet GNS3")
    parser.add_argument("--source-dir", "-s", help="Répertoire source (par défaut: auto-détection intelligente)")
    parser.add_argument("--no-backup", action="store_true", help="Ne pas créer de sauvegarde")
    
    args = parser.parse_args()
    
    # Auto-détection intelligente du répertoire source
    if not args.source_dir:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        # On essaie d'abord de retrouver la racine du projet GNS3 à partir de target_dir
        project_root = find_project_root(args.target_dir)

        router_count = 0
        if project_root:
            try:
                mapping = find_router_mapping(project_root)
                router_count = len(mapping)
            except Exception:
                router_count = 0

        # Candidats pour les topologies complexes (>=14 routeurs)
        complex_candidates = [
            os.path.join(os.path.dirname(script_dir), "output_complex"),
            os.path.join(os.path.dirname(script_dir), "outputcomplexe"),
            os.path.join(project_root, "output_complex") if project_root else None,
            os.path.join(project_root, "outputcomplexe") if project_root else None,
        ]

        # Candidats "simples" (comportement historique: dossier output)
        simple_candidates = [
            os.path.join(os.path.dirname(script_dir), "output"),
            os.path.join(project_root, "output") if project_root else None,
            "output",
        ]

        chosen = None

        # Si on a au moins 14 routeurs dans le projet GNS3,
        # on essaie d'abord les dossiers complexes
        if router_count >= 14:
            for path in complex_candidates:
                if path and os.path.isdir(path):
                    chosen = os.path.abspath(path)
                    break

        # Sinon (ou si aucun dossier complexe n'existe), on retombe
        # sur le comportement standard basé sur "output"
        if not chosen:
            for path in simple_candidates:
                if path and os.path.isdir(path):
                    chosen = os.path.abspath(path)
                    break

        # Dernier recours: on garde l'ancien fallback
        if not chosen:
            project_root_default = os.path.dirname(script_dir)
            chosen = os.path.join(project_root_default, "output")

        args.source_dir = chosen
        print(f"Répertoire de sortie auto-détecté: {args.source_dir}\n")
    
    deploy_configs(args.source_dir, args.target_dir, not args.no_backup)
