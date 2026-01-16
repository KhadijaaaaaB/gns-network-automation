# jinja2 templates
import json
import os

from jinja2 import Environment, FileSystemLoader

from addressing import generate_ipv6, generate_router_id, get_router_id


def load_intent(intent_file="intent/network.json"):
    with open(intent_file, "r") as f:
        return json.load(f)


def generate_router_data(intent, as_name):
    # ANCIEN :
    # as_data = intent["autonomous_systems "][as_name]
    # NOUVEAU (sans espace dans le nom de la clé JSON) :
    as_data = intent["autonomous_systems"][as_name]
    routers = []

    for router in as_data["routers"]:
        loopback_ip = generate_ipv6(
            as_data["address_plan"]["loopback_base"], router["hostname"]
        )
        router_id = generate_router_id(router["hostname"])

        # NOUVEAU : ID numérique pour generate_ipv6 (ex : "4.4.4.4" -> 4)
        router_num_id = int(str(router_id).split(".")[0])

        router_data = {
            "hostname": router["hostname"],
            "AS_name": as_name,
            "loopback_ip": loopback_ip,
            "router_id": router_id,
            "interfaces": [],
            "igp": as_data["igp"],
            "asn": as_data["as_number"],
            "ebgp_peers": [],
        }

        # Generate interface IPs using your function
        for intf in router["interfaces"]:
            neighbor_hostname = intf.get("neighbor")
            neighbor_id = None

            if neighbor_hostname and neighbor_hostname.startswith("R"):
                neighbor_id = get_router_id(neighbor_hostname)

            # ANCIEN :
            # interface_ip = generate_ipv6(
            #     as_data["address_plan"]["physical_base"], router_id, neighbor_id
            # )

            # NOUVEAU : utiliser l'ID numérique pour generate_ipv6
            interface_ip = generate_ipv6(
                as_data["address_plan"]["physical_base"], router_num_id, neighbor_id
            )

            router_data["interfaces"].append(
                {
                    "name": intf["name"],
                    "ip": interface_ip,
                    "neighbor": neighbor_hostname,
                }
            )

            # Detect eBGP
            if intf.get("remote_as") and intf["remote_as"] != as_data["as_number"]:
                # ANCIEN :
                # router_data["ebgp_peers"].append(
                #     {
                #         "ip": "TODO:resolve_neighbor_ip",  # Next step
                #         "remote_as": intf["remote_as"],
                #         "interface": intf["name"],
                #     }
                # )

                # NOUVEAU : lire directement l'IP du voisin depuis l'intent
                neighbor_ip = intf.get("neighbor_ip")

                router_data["ebgp_peers"].append(
                    {
                        "ip": neighbor_ip,
                        "remote_as": intf["remote_as"],
                        "interface": intf["name"],
                        "neighbor": neighbor_hostname,
                    }
                )

        # iBGP peers (inchangé, on garde l'ancienne logique)
        router_data["ibgp_peers"] = [
            {
                "ip": generate_ipv6(
                    as_data["address_plan"]["loopback_base"], r["hostname"]
                )
            }
            for r in as_data["routers"]
            if r["hostname"] != router["hostname"]
        ]

        routers.append(router_data)

    return routers


# create output dir if doesn't already exist
os.makedirs("output", exist_ok=True)
env = Environment(loader=FileSystemLoader("templates"))

# ANCIEN BLOC DE TEST (R4 en dur) :
# if __name__ == "__main__":
#     template = env.get_template("router_bgp.j2")
#     router_data = { ... }
#     config_output = template.render(**router_data)
#     ...

# NOUVEAU BLOC DE TEST : BGP pour R4 à partir de l'intent (AS_Y)
if __name__ == "__main__":
    # 1) Charger l'intent de test
    intent = load_intent("intent/intent_test.json")

    # 2) Choisir l'AS qui contient R4
    as_name = "AS_Y"

    # 3) Générer les données routeur par routeur
    routers = generate_router_data(intent, as_name)

    # 4) Charger le template BGP
    bgp_tpl = env.get_template("router_bgp.j2")

    # 5) Ne garder que R4
    for r in routers:
        if r["hostname"] != "R4":
            continue

        config_output = bgp_tpl.render(**r)
        print(config_output)

        with open("output/R4_bgp.cfg", "w") as f:
            f.write(config_output)
