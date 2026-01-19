# GNS PROJECT : NETWORK AUTOMATION (2025-2026)
This project automates the configuration of a multi-AS network using GNS3.

## Project Overview
The goal is to move away from manual, error-prone configuration by defining "Network Intents" and using a script to generate Cisco router configurations automatically.

The tryout network described in the intent file `intent/network.json` consists of three main sections:

- **AS X:** Uses the RIP routing protocol. 
- **AS Y:** Uses the OSPF routing protocol.
- **AS Z:** A third system connected via eBGP.
- **Connectivity:** Communication between ASes is handled via eBGP (with community-based policies) and iBGP.

## Features implemented 
- **Automated Addressing:** Generates loopback IPv6 (`/128`), router IDs, and link subnets (`/64`) automatically.

- **Schema validation:** Uses `jsonschema` to verify the `network.json` structure before generating configurations.

- **BGP Policy Managment:** Automates route tagging (inbound) and filtering (outbound) using BGP communities based on AS relationships.

- **eBGP Border Detection:** Automatically identifies border routers and resolves neighbor IPs by cross-referencing address plans.

- **OSPF Optimization:** Supports manual OSPF cost configuration via the intent file.

- **Automated Deployment:** Includes scripts to map router hostnames to GNS3 UUIDs and deploy `.cfg` files directly into the GNS3 project structure.

## Repository Structure
- `/intent`: Contains `network.json` (network state) and `schema.json` (validation rules).

- `/src`: The Python source code that processes the intent file.

    - `main.py`: Executable file.

    - `generator.py`: Logic for parsing intent and rendering templates.

    - `addressing.py`: IPv6 and Router-ID generation.

    - `validate.py`: JSON schema validation utility.

    - `deploy_nouveau.py`: Advanced script for deploying configs to GNS3 project folders.

- `/templates`: Jinja2 templates for Cisco configuration files (RIP, OSPF, BGP).

- `/output`: The final generated .cfg files for each router.

## How to use

### Prerequisite 

Ensure all dependencies are installed and you have access to your GNS3 environment:

``` pip install jinja2 jsonschema ```

### Define network intent

Edit the `intent/network.json` or create a new `intent.json` in `intent/` to reflect your topology (network map, routing protocols, policies).

- Note for deployment: If you plan to use the automated deployment feature, ensure each router in your JSON file has a "console_port" defined.

### Generate and Deploy configurations

You can now use the `src/main.py` script to generate configurations with an optional deployment step. 

#### Option A : Generate Only 
Generates `.cfg` files in the `/output` folder without modifying your running lab. 

``python3 src/main.py --file network.json``

#### Option B : Generate and Deploy (Directly to routers, live)
Generates configurations and immediately pushes them to the routers via their console ports.

``python3 src/main.py --file network.json --deploy``
- Note for deployment: If you plan to use the automated deployment feature, ensure each router in your JSON file has a "console_port" defined.

### Alternative Deployment 
If you prefer to deploy by overwriting GNS3 startup-config files (mapping via UUIDs), use the dedicated deployment script:

!!!!!!!!!!!!!!!!!! FINISH THIS PART !!!!!!!!!!!!!!!!!!!!!!!