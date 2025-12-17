#jinja2 templates
from jinja2 import Environment, FileSystemLoader

env = Environment(loader=FileSystemLoader('templates'))

if __name__ == "__main__":
    template = env.get_template('router_ospf.j2')

    router_data = {
        "hostname": "R4",
        "loopback_ip": "FC00:0:0:4::1",
        "ospf_cost": 50,
        "interfaces": [
            {"name": "FastEthernet0/0", "ip": "2001:4:5::1"},
            {"name": "GigabitEthernet1/0", "ip": "2001:4:6::1"}
        ],
        "router_id": 4,
    }

    config_output = template.render(router_data)
    print(config_output)
    with open("output/R4.cfg", "w") as f:
        f.write(config_output)
