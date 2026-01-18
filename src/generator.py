# jinja2 templates
import json
import os

from jinja2 import Environment, FileSystemLoader

from addressing import generate_ipv6, generate_router_id


def load_intent(intent_file="intent/network.json"):
    with open(intent_file, "r") as f:
        return json.load(f)

def correspondance_table(intent):
    router_lookup = {}
    for as_name in intent["autonomous_systems"]:
        as_data = intent["autonomous_systems"][as_name]
        for router in as_data["routers"]:
            router_lookup[router["hostname"]] = router["id"]
    return router_lookup

def generate_router_data(intent, as_name):
    """
    Generate router data for all routers in the specified autonomous system.
    Args:
        intent (dict): The network intent data.
        as_name (str): The name of the autonomous system.
    Returns:
        list: A list of router data dictionaries.
    """
    router_lookup = correspondance_table(intent)
    as_data = intent["autonomous_systems"][as_name]
    neighbor_policies = as_data.get("neighbors", {})
    routers = []

    for router in as_data["routers"]:
        router_num = router["id"]
        router_data = {
            "hostname": router["hostname"],
            "AS_name": as_name,
            "loopback_ip": generate_ipv6(as_data["address_plan"]["loopback_base"], router_num),
            "router_id": generate_router_id(router["hostname"], router_num),
            "interfaces": [],
            "igp": as_data["igp"],
            "asn": as_data["as_number"],
            "ebgp_peers": [],
        }

        # Generate interface IPs and neighbor info
        for intf in router["interfaces"]:
            neighbor_hostname = intf.get("neighbor")
            neighbor_num = router_lookup.get(neighbor_hostname)

            interface_ip = generate_ipv6(as_data["address_plan"]["physical_base"], router_num, neighbor_num)

            router_data["interfaces"].append(
                {
                    "name": intf["name"],
                    "ip": interface_ip,
                    "neighbor": neighbor_hostname,
                    "ospf_cost": intf.get("ospf_cost"),
                }
            )
            # Detect eBGP
            
            if intf.get("remote_as") and intf["remote_as"] != as_data["as_number"]:
                remote_as = intf["remote_as"]
                remote_as_data = None
                for _, other_as in intent["autonomous_systems"].items():
                    if other_as["as_number"] == remote_as:
                        remote_as_data = other_as
                        break

                # Find the neighbor's specific IP on that link
                remote_ip = "Unknown"
                if remote_as_data:
                    # Generate the IP from the neighbor's perspective
                    # (Using neighbor_num as the source and router_num as the neighbor)
                    remote_ip = generate_ipv6(
                        remote_as_data["address_plan"]["physical_base"], 
                        neighbor_num, 
                        router_num
                    )

                # On cherche la policy déclarée dans intent["..."][AS_Y]["neighbors"]["65001"]
                pol = neighbor_policies.get(str(remote_as), {})  # clé JSON = string
                community_in = pol.get("community_in")  # ex: "65002:20"
                export_policy = pol.get("export_policy")  # NEW
                # NEW: export filtering fields (OUT)
                community_match = None
                community_list = None
                route_map_out = None

                if export_policy == "ONLY_COMMUNITY_65002_20":
                    community_match = "65002:20"
                    community_list = "CL-ONLY-65002-20"
                    route_map_out = f"RM-OUT-{remote_as}-ONLY-65002-20"

                router_data["ebgp_peers"].append({
                    "ip": remote_ip, 
                    "remote_as": remote_as,
                    "interface": intf["name"],

                    # NEW: champs nécessaires au tagging
                    "community_in": community_in,
                    "route_map_in": f"RM-IN-{remote_as}" if community_in else None,
                    # OUT filtering (NEW)
                    "export_policy": export_policy,
                    "community_match": community_match,
                    "community_list": community_list,
                    "route_map_out": route_map_out,
                })

        # iBGP peers
        router_data["ibgp_peers"] = [
            {"ip": generate_ipv6(as_data["address_plan"]["loopback_base"], r["id"])}
            for r in as_data["routers"] if r["hostname"] != router["hostname"]
        ]
        routers.append(router_data)
    return routers


# create output dir if doesn't already exist
os.makedirs("output", exist_ok=True)
env = Environment(loader=FileSystemLoader("templates"))


if __name__ == "__main__":
    template = env.get_template("router_ospf.j2")

    router_data = {
        "hostname": "R4",
        "loopback_ip": "FC00:0:0:4::1",
        "ospf_cost": 50,
        "interfaces": [
            {"name": "FastEthernet0/0", "ip": "2001:4:5::1"},
            {"name": "GigabitEthernet1/0", "ip": "2001:4:6::1"},
        ],
        "router_id": 4,
    }

    config_output = template.render(**router_data)
    print(config_output)

    output_file = f"output/{router_data['hostname']}.cfg"

    with open(output_file, "w") as f:
        f.write(config_output)
