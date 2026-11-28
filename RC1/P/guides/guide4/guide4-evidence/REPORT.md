# Guide 4 completion report

Used the existing running `guide4` project (`81939abb-6d5b-4509-8fe8-9ffeb92ade7d`) through its local API and actual router/VPCS consoles. The complete guide, Annex A and topology diagrams were read. Part 3 uses the user-confirmed **172.25.156.0/22**.

| Exercises | Initial state | Work and verification |
|---|---|---|
| 1.1 | Base IPv4 configuration present | Addresses/routes inspected; connectivity verified during the experiments. |
| 1.2, 1.2.1–1.2.4 | NAT building blocks present; PAT active | Ran dynamic NAT without overload, captured both R3 links, verified pool exhaustion, clearing and reassignment. First PC2 success at 62.53 seconds in the 60-second timeout experiment. Restored 86400 seconds. |
| 1.3.1–1.3.2 | PAT rule present | Restored PAT and tested both PCs with ICMP, UDP/TCP ports 80/22. Verified translations, statistics and packet captures. |
| 1.4.1, both occurrences | Static mapping absent | Recorded direct-private-address failure; added `.100 ↔ 192.168.102.158` static NAT and verified 5/5 replies from PC5. |
| 2.1.1, 2.2 | R1 pool 1 and exclusions present | Verified acquire/renew/release/reacquire, bindings, counters and DHCP capture. Also configured/tested the optional remaining LAN pools and R2 relay. |
| Part 3, 2.2.1–2.2.6 | ESW/switch/PC extension absent | Added only the diagram's missing ESW1, Switch5–8 and PC7–14; configured subnetting, VLANs, trunks, routed links, routes, DHCP pools and relays. All eight clients obtained correct leases; every VLAN reached PC1 and PC5. All 32 client tests received replies; one initial lost gateway reply was followed by a 5/5 retest. Both ESW interconnections passed 5/5 in each direction. |
| 3.1.2–3.1.4, router portions | IPv6 absent | Configured IPv6 routing, automatic link-local, `2001:5755:1:1::156/64`, and `2001:5755:1:2::/64 eui-64` on R3 g0/0. Verified active addresses, both connected prefixes and local routes. |
| 3.1.5, VPCS portion | No global IPv6 addresses | Executed `ip auto` on PC5/PC6; both obtained a global address. Each reached R3's link-local and manual global address with 5/5 replies. |

**Physical Ethernet work deliberately unfinished:** 3.1.1; laptop interface resets/address inspection and Cloud-link captures in 3.1.2–3.1.4; laptop pings/capture in 3.1.5. No Cloud was created or connected, and no Mac network settings were changed. Follow pages 10–13 with the actual Ethernet hardware when returning to these exercises.

**Other verification limitation:** supplementary VPCS pings to R3's second-prefix EUI-64 address returned `host ... not reachable`. They are not marked passed. R3's address/routes and advertisements for both prefixes were verified; the capture shows repeated VPCS router solicitations and no Echo Request to that target. The precise VPCS cause was not established. The required laptop tests remain pending.

**Preservation and saving:** all original nodes/links and original switch configurations remain. PC1, PC3 and PC4 were restored to their original static settings after their DHCP experiments; all six original PCs retain their original IPv4 addresses/gateways. PAT remains enabled and static NAT remains usable. `write memory` succeeded on R1/R2/R3/ESW1; each running configuration matches startup. Every VPCS was saved. The `.gns3` project file matches the live 26-node/26-link topology; all nodes remain running. Captures are stopped.

Evidence:

- `save-verification.json`, `final-audit.txt`, and `*-final-running.cfg` / `*-final-startup.cfg` verify saving.
- `exercise-notes.md` explains the experiments, observations, remaining physical tasks and IPv6 limitation.
- `subnet-plan.md` contains the addressing table and allocation diagram.
- `part1-execution.txt`, `part2-execution.txt`, `dhcp-remaining-execution.txt`, `part3-verification.txt`, `part4-execution.txt` and per-device logs contain actual console output.
- Packet captures are in `../untitled/project-files/captures/`; analyzed packet summaries and RA details are in this evidence directory.
- `guide4-before-full-guide-20261110-113538.tar.gz` is the verified pre-change full project backup. `original-to-final-config.diff` records the configuration changes.
