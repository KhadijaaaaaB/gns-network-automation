# GNS PROJECT : NETWORK AUTOMATION (2025-2026)
This project automates the configuration of a multi-AS network using GNS3.

## Project Overview
The goal is to move away from manual, error-prone configuration by defining "Network Intents" and using a script to generate Cisco router configurations automatically.

The network consists of two main sections:

- **AS X:** Uses the RIP routing protocol. 
- **AS Y:** Uses the OSPF routing protocol.
- **Connectivity:** Communication between ASes is handled via eBGP and iBGP.

## Features to implement
- **Automated Addressing:** The script will take an IP range and automatically assign subnets to physical and loopback interfaces.

- **Policy Management:** We will automate BGP policies based on business relationships (Customer, Provider, or Peer).

- **Route Filtering:** Using BGP communities to control which paths are advertised.

- **OSPF Optimization:** Ability to manually set link costs for better traffic distribution.

## Repository Structure
- `/intent`: Contains the intent.json file describing our network setup.

- `/src`: The Python source code that processes the intent file.

- `/templates`: Jinja2 templates for Cisco configuration files.

- `/output`: The final generated .cfg files for each router.

## How to use
1. Edit the `intent/intent.json` file to reflect changes in the network map or policies.

2. Run the automation script: `python3 src/main.py`.

3. Copy the generated files from `/output` into your GNS3 project directory.
