# GNS PROJECT : NETWORK AUTOMATION (2025-2026)
This project provides a complete framework for automating the configuration of multi-AS networks within GNS3. It uses a Model-Driven approach: you define your network intent in JSON, and the system generates and deploys the corresponding Cisco IOS configurations.

## Project Overview
The goal is to move away from manual, error-prone configuration by defining "Network Intents" and using a script to generate Cisco router configurations automatically.
- **Model-Driven Design:** Define topology, AS relationships, and routing protocols in a single network.json file.
- **Automated Addressing:** Generates IPv6 loopbacks (/128), link subnets (/64), and Router IDs automatically.
- **Multi-Protocol Support:** Templates for RIPng, OSPFv3, iBGP, and eBGP.
- **Intelligent BGP Policies:** Automatically identifies border routers.
    - Implements Valley-Free routing using BGP communities (Customer/Peer/Provider).
    - Automates Local Preference and community tagging.
- **Safety & Validation:** Uses jsonschema to validate your network intent before any code is generated.
- **Advanced Deployment:** Live Deployment: Push configs directly to running routers via Telnet/Console.


## Repository Structure
- `intent/`: Contains `network.json` (network state) and `schema.json` (validation rules).

- `src/`: Core logic.

    - `main.py`: Executable file.

    - `generator.py`: Data processing and Jinja2 rendering

    - `addressing.py`: IPv6 and Router-ID generation.

    - `validate.py`: JSON schema validation.

    - `remote_deploy.py`: Telnet-based deployment.

- `templates/`: Jinja2 templates for Cisco configuration files (RIP, OSPF, BGP).

- `utils/` : Offline deployment tools (UUID mapping)

- `output/`: The final generated .cfg files for each router. (created at runtime)

## Installation & Setup
### Clone the Repository
First, clone the project from GitHub and navigate into the directory:
```
git clone https://github.com/khadijaaaaab/gns-network-automation.git
cd gns-network-automation
```

### Install Dependencies 

Ensure you have Python installed, then install the required libraries for template rendering, schema validation, and remote communication:

```
pip install jinja2 jsonschema netmiko 
```

### GNS3 Setup: 
Ensure your routers are running and their console ports match those defined in your network.json (e.g., 5014).

## Usage

### Define your intent

Edit the `intent/network.json` or create a new `your_network_intent.json` in `intent/`. Define your Autonomous Systems, their IGP (RIP or OSPF), and the physical interfaces.

### Generate and Live Deploy

The `main.py` script handles both generation and (optionally) live deployment.

- **Generate only :**

``` 
python3 src/main.py --file network.json 
```
- **Generate and Push to Routers:**

```
python3 src/main.py --file network.json --deploy 
```
*Note: This uses the console_port defined in your JSON to connect via Telnet.* 

### Alternative Offline Deployment
If you want to update the GNS3 project files directly (so they persist on the next boot of the lab):

- **Windows (Drag & Drop):** Drag your GNS3 project folder onto `utils/deploy_dragdrop.bat`.
- **CLI:** `python3 utils/deploy_dragdrop.py /path/to/gns3/project`
*This script automatically maps hostnames to GNS3's internal UUID folders and applies necessary configuration fixes for eBGP source interfaces.*

## Technical Notes
- **IPv6 Only:** Physical interfaces are configured as IPv6-only to prevent accidental dual-stack issues.

- **Loop Prevention:** The system automatically configures Route-Maps to prevent BGP routes from being re-redistributed back into IGPs (RIP/OSPF).

- **Reset Feature:** The live deployment script includes a "Reset" phase that cleans old OSPF/RIP/BGP processes before applying new ones to ensure a clean state.
