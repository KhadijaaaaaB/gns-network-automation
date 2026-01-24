from netmiko import ConnectHandler
import os
from concurrent.futures import ThreadPoolExecutor


def deploy_to_router(router_info, reset=True):
    """
    Connects to a router via Telnet and pushes the generated config file.
    """
    hostname = router_info['hostname']
    port = router_info['port']
    config_file_path = router_info['config_file_path']

    device = {
        'device_type': 'cisco_ios_telnet',
        'host': '127.0.0.1',
        'port': port,
        'fast_cli': False,
    }

    if not os.path.exists(config_file_path):
        print(f"[Error] Config file not found: {config_file_path}")
        return

    try:
        with ConnectHandler(**device) as net_connect:
            if reset:
                print(f"--- [RESET] Nettoyage de la configuration sur {hostname} ---")
                # On force un remplacement de la config par un fichier vide ou minimal
                # Ou plus simplement, on peut envoyer une commande pour effacer les interfaces/protocoles
                # Une méthode radicale en Telnet GNS3 est d'envoyer 'write erase' + 'reload' 
                # mais cela coupe la session. On va privilégier un nettoyage des protocoles :
                net_connect.send_config_set([
                    "no ipv6 router ospf 1",
                    "no ipv6 router rip " + router_info.get('as_name', 'AS_X'),
                    "no router bgp " + str(router_info.get('as_number', '')),
                    "ip bgp-community new-format"
                ])
                net_connect.send_command("clear bgp ipv6 unicast *")
                
            net_connect.send_config_set(["no logging console"])
            print(f"--- Deploying to {hostname} (Port {port}) ---")
            # Netmiko handles 'configure terminal' automatically
            output = net_connect.send_config_from_file(config_file_path)
            save_output = net_connect.send_command('write memory', expect_string=r"\[confirm\]|#")
            if 'confirm' in save_output:
                save_output += net_connect.send_command('\n', expect_string=r"#")
            print(f"[{hostname}] Save result : {save_output.strip()}.")
            net_connect.save_config() # Performs 'write memory'
        print(f"[OK] Configuration successfully pushed to {hostname}.\n")
    except Exception as e:
        print(f"[FAILED] Could not connect to {hostname}: {e}\n")

def deploy_parallel(router_list, max_workers=8):
    """
    Deploy configurations to multiple routers in parallel.
    """
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        executor.map(deploy_to_router, router_list)

    