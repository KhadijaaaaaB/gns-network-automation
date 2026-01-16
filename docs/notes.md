# Project Notes

This file collects design decisions, conventions, and small implementation details that are easy to forget but important for understanding or extending the project.

---

## Interface addressing conventions

- Physical interfaces participating in the lab are **IPv6-only**.  
- IPv4 is intentionally disabled on these links to keep the focus on IPv6 routing (RIPng/OSPFv3/BGP for IPv6).

### Why `no ip address` in templates?

In each interface block of the Jinja2 templates, the line `no ip address` is added to make it explicit that the interface must not receive any IPv4 address.

Reasons:

- Prevent accidental dual-stack: avoids someone later adding `ip address ...` on an interface that is supposed to be IPv6-only.
- Make intent visible in the config: when reading device configs, it is immediately clear that only IPv6 is expected on these links.
- Template clarity: keeps the generated configs consistent regardless of any default behaviour of the platform.

In short, `no ip address` documents and enforces the design decision "this interface is IPv6-only".

---

## Directory layout (reminder)

- `intent/`: JSON describing the desired network state (topology, addressing, routing protocols, policies, etc.).
- `templates/`: Jinja2 templates used to render device configurations from the intent data.
- `src/`: Python code that parses the intent, renders templates, and orchestrates generation/deployment.
- `output/`: Generated configuration files per device; safe to delete/regenerate.

---
## Progress ✅

- [x] **Addressing automation**: `addressing.py` auto-generates loopback IPs, router-IDs, and link IPs from hostnames
- [x] **Unified IP generation**: Single `generate_ipv6()` function for both loopbacks (`/128`) and links (`/64`)
- [x] **Template generation**: `generator.py` creates RIP/OSPF/BGP configs per router
- [x] **iBGP auto-discovery**: All routers in AS peer via loopbacks automatically
- [x] **eBGP border detection**: `remote_as` ≠ local AS → border router
- [X] **Schema Validation**: Integrated jsonschema in `src/validate.py` to verify the `network.json` structure before generation.
- [X] **eBGP neighbor IP resolution**: Completed by cross-referencing remote AS address plans and IDs.
- [X] **OSPF cost automation**: Use `ospf_cost` from intent in templates
- [X] **Intent schema**: Define JSON schema/validation for `intent/network.json`

---

## Open questions / TODOs

- **Document BGP policy conventions** (communities, local-pref, customer/peer/provider relationships)
- **OSPFv3 template**: Create proper `router_ospf_v3.j2` (replaces `router ospf 1` with `ipv6 router ospf 1`)
- **Config validation**: Add function to test generated configs against manual GNS3 configs
- **Deployment**: Drag-and-drop script to copy `output/*.cfg` to GNS3 project folders
