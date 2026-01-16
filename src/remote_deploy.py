from netmiko import ConnectHandler
import os

def deploy_to_router(hostname, port, config_file_path):
    """
    Connects to a router via Telnet and pushes the generated config file.
    """
    device = {
        'device_type': 'cisco_ios_telnet',
        'host': '127.0.0.1',
        'port': port,
    }

    if not os.path.exists(config_file_path):
        print(f"[Error] Config file not found: {config_file_path}")
        return

    try:
        print(f"--- Deploying to {hostname} (Port {port}) ---")
        with ConnectHandler(**device) as net_connect:
            # Netmiko handles 'configure terminal' automatically
            output = net_connect.send_config_from_file(config_file_path)
            print(output)
            net_connect.save_config() # Performs 'write memory'
        print(f"[OK] Configuration successfully pushed to {hostname}.\n")
    except Exception as e:
        print(f"[FAILED] Could not connect to {hostname}: {e}\n")

    