# Guide 4 — experiment notes

The source is the local “Guide 4 - RC1 - NAT-PAT-DHCP-IPv6 26-27.pdf”, pages 1–16, including the topology diagrams on pages 2, 8 and 10. Annex A row 125478 supplies X=156, Y=157 and W=158. The user separately confirmed 172.25.156.0/22 for Part 3.

## Existing work found in the initial audit

The base topology had R1–R3, Switch1–Switch4 and PC1–PC6. All IPv4 interface addresses, base routes and PC settings matched the page 2 diagram and Annex A. R3 had the NAT pool, ACL 2, inside/outside interfaces and overload enabled. R1 had DHCP pool 1 and the required exclusions. There was no static NAT mapping, no Part 3 extension, and no global IPv6 addressing. These findings establish configuration presence; they do not establish that past experiments were performed.

The initial running configurations and address displays are in `R1-audit.txt`, `R2-audit.txt`, `R3-audit.txt` and `PC1-audit.txt` through `PC6-audit.txt`. A full project backup was made before mutations: `guide4-before-full-guide-20261110-113538.tar.gz`. It contains 82 entries, including the original `.gns3` file and device state/configuration files.

## Part 1: NAT/PAT observations

- **1.1:** Base addressing/routes were present. The later executed pings verify usable routing through R1, R2 and R3. PC5 and PC6 retain no IPv4 default gateway, as required.
- **1.2 / 1.2.1:** Temporarily used dynamic NAT without overload. PC1 received five replies from PC5; PC2 received host-unreachable responses while PC1 held the only pool address. Public capture packets use source 192.168.102.157; private capture packets retain the corresponding 192.168.1.100 or 192.168.1.200 source. Requests and replies undergo opposite translations. The rejected PC2 requests do not reach the public link.
- **1.2.2:** After clearing dynamic translations, PC2 received five replies from PC6 and occupied the pool address. Clearing runtime translations releases the one-address pool for another inside host.
- **1.2.3:** With the generic NAT timeout set to 60 seconds, PC2's last failed sample was at 58.39 seconds and its first successful sample at 62.53 seconds, measured from the end of PC1's ping command. The observed delay includes expiry processing and sampling intervals. See `nat-timeout-timing.txt` and `part1-execution.txt`.
- **1.2.4:** Restored 86400 seconds, the IOS default.
- **1.3.1:** Restored PAT and repeated both pings successfully. Both private source addresses appear in the private capture, but share 192.168.102.157 on the public capture. Translation entries distinguish the conversations by protocol and identifier/port. PAT conserves public addresses and supports concurrent clients; one-to-one dynamic NAT cannot share the single pool address between clients.
- **1.3.2:** Executed UDP and TCP probes to ports 80 and 22 from both PC1 and PC2. Router tables recorded both protocols/ports. The TCP capture includes SYN, SYN/ACK, ACK, data and teardown. These are VPCS test responses, not evidence of actual HTTP or SSH servers.
- **1.4.1 (first occurrence):** PC5's direct ping to 192.168.1.100 produced `No gateway found`. The guide explicitly leaves PC5 without a gateway; this failure occurs before sending a routed private-network request. It is not, by itself, proof that a firewall blocks incoming packets.
- **1.4.1 (second occurrence):** Added `ip nat inside source static 192.168.1.100 192.168.102.158`; PC5 then received five replies from the static public address. The private capture has destination 192.168.1.100 and the public capture has destination 192.168.102.158. Static NAT supports a stable externally reachable address for an inside service; static PAT can expose selected service ports instead of an entire address.

Captures `1-2-dynamic-*`, `1-3-pat-*`, and `1-4-static-*` remain in the existing project's `project-files/captures` directory. TSV packet summaries are stored here. The original PAT rule, pool, ACL and interface roles were retained in the final configuration.

## Part 2: DHCP observations

**2.1.1:** R1's existing pool serves 192.168.1.0/24 with default router 192.168.1.1. The exclusions reserve .1–.100 and .200–.254, leaving .101–.199 for dynamic clients.

**2.2:** Executed `ip dhcp`, `ip dhcp -r`, `ip dhcp -x` and `ip dhcp`, checking bindings and server counters after each step. The capture records DISCOVER (1), OFFER (2), REQUEST (3), ACK (5) and RELEASE (7). Initial acquisition and the VPCS renewal command used .101; after release the next allocation was .102. The VPCS `-r` command generated another discovery exchange in this capture, rather than a conventional unicast T1 renewal. RELEASE removed the binding. R1 supplied both leases from the correct range.

After collecting the required lifecycle evidence, PC1 was released and restored to its original 192.168.1.100/24 and 192.168.1.1 gateway to preserve the guide's static NAT experiment. The DHCP server remains enabled. The lifecycle experiment is verified; PC1's final saved mode is static.

## Part 3: addressing and design

See `subnet-plan.md` for the table, usable ranges, capacity calculation and allocation diagram. The original topology was extended, retaining every original node and link. The additions follow page 8:

- ESW1 f0/0 ↔ R1 f1/0; ESW1 f0/1 ↔ R2 f1/0.
- ESW1 f1/0, f1/1, f1/2 ↔ Switch5, Switch6, Switch7 e0 respectively.
- R2 f1/1 ↔ Switch8 e0.
- Each new switch uses e1 and e4 for its two PCs; e0 is an 802.1Q uplink. Switch5 carries VLANs 2/3; Switch6 4/5; Switch7 6/7; Switch8 8/9.
- The available EtherSwitch router template supplies ESW1's routed FastEthernet0/0 and 0/1 ports and its NM-16ESW module. VLAN2–VLAN7 gateways are SVIs; the existing R2 hardware implements VLAN8/9 gateways as 802.1Q subinterfaces on f1/1.
- R1 has all eight VLAN DHCP pools. ESW1's SVIs and R2's subinterfaces relay to 192.168.3.1, as specified. Each gateway address is excluded from its pool.
- Existing R1 and R2 default routes remain. R1 and R2 have routes for the new /22 via their ESW1 neighbors, and ESW1 defaults to R2. R3 has a return route for the new /22 via R2. ACL 2 additionally permits the new private block so the new VLAN clients can use the existing PAT pool to reach PC5/PC6.

Initial router-to-ESW pings ran while the new interfaces were coming up and lost packets. The subsequent verification repeated all four directions with 5/5 replies. All eight DHCP clients received leases. The 32 client ping tests all received replies: eight gateway tests, sixteen tests from the VLANs to PC1/PC5, and eight PC7 tests to the VLAN clients (including itself). PC8 initially lost one gateway reply; its separate retest returned 5/5. Results and leases are recorded in `part3-verification.txt`, `part3-test-summary.json`, `PC8-retest.txt` and `vlan-leases.json`. PC7's initial console reset was resolved by restarting only that newly created, unconfigured VPCS node; subsequent console commands and DHCP succeeded.

## Part 4: independent tasks and physical work

The executed independent router commands were exactly the guide's `ipv6 unicast-routing`, `ipv6 enable` and `no shutdown` on g0/0, followed by `ipv6 address 2001:5755:1:1::156/64` and `ipv6 address 2001:5755:1:2::/64 eui-64`. Actual execution/verification is recorded in `part4-execution.txt` and per-device logs.

The link-local address is generated automatically; the guide does not assign a manual link-local value. Modified EUI-64 inserts `ff:fe` into the interface MAC and flips its universal/local bit to form the interface identifier. The same identifier is used with the second global /64. A disadvantage is that the identifier exposes a stable MAC-derived identity and persists across prefixes. A laptop still uses router advertisements and SLAAC regardless of whether the router's own global interface identifier was assigned manually or generated with EUI-64.

IPv6 address resolution uses Neighbor Solicitation to a solicited-node multicast address and Neighbor Advertisement responses; it does not use IPv4 ARP. SLAAC hosts learn on-link prefixes and autonomous configuration flags from Router Advertisements and perform Duplicate Address Detection before using tentative addresses. Laptop privacy/stable-address behavior must be observed on the actual laptop; it cannot be concluded from the VPCS-only tests.

**Left unfinished by explicit user restriction:** 3.1.1; the physical Ethernet reset, laptop information, and Cloud-link packet capture portions of 3.1.2–3.1.4; and the laptop `ping6` and Cloud capture portions of 3.1.5. No Cloud was created or connected. No physical network interface, Wi-Fi setting, host routing table or other Mac network setting was changed.

When returning to these exercises, connect the laptops/classroom Ethernet network as in page 10, select the actual Ethernet adapter in a Cloud connected to Switch4's free e3 port, enable IPv6 on the laptops, and perform the interface reset, captures and address displays in the guide's order. Use R3's **observed** link-local address with the laptop interface scope, and both **observed** global addresses for the three laptop pings. The existing router/VPCS tests are supplementary and do not complete the physical exercises.


## Additional completed DHCP checks

The optional Part 2 pools for the other original private LANs were added as LAN2 (192.168.2.0/24, gateway 192.168.2.254) and LAN3 (192.168.3.0/24, gateway 192.168.3.1). All existing router and static PC addresses were excluded. R2 g0/0 relays to 192.168.3.1. PC3 obtained 192.168.3.2 locally and PC4 obtained 192.168.2.2 through the relay. Both reached PC5. After testing, both released their leases and their original static addresses/gateways were restored and saved. See `dhcp-remaining-execution.txt` and the `2-optional-lans-dhcp-*` captures.

## Observed IPv6 results and limitation

R3 g0/0's actual MAC is `ca03.d20b.0008`. Its modified EUI-64 identifier is `c803:d2ff:fe0b:8`, producing:

- Link-local: `fe80::c803:d2ff:fe0b:8`.
- Manual global: `2001:5755:1:1::156/64`.
- EUI-64 global: `2001:5755:1:2:c803:d2ff:fe0b:8/64`.

The first immediate interface/route displays showed tentative addresses while DAD ran. The later `ipv6-settled.txt` records all addresses as active and five routing entries: both connected /64s, both local /128s, and FF00::/8. No address was manually forced out of tentative state.

PC5's observed global address is `2001:5755:1:1:2050:79ff:fe66:6804/64`; PC6's is `2001:5755:1:1:2050:79ff:fe66:6805/64`. These are the addresses actually generated by VPCS, transcribed verbatim. Each PC returned 5/5 replies from R3's link-local and manual global address. The router neighbor table records the PCs.

The supplementary VPCS pings to R3's second-prefix EUI-64 global address failed with `host ... not reachable`; they are **not marked passed**. The capture contains repeated Router Solicitations during those attempts, without Echo Requests to the second-prefix target. Router Advertisements do advertise both /64s with on-link/autonomous flags and a 1800-second router lifetime; both connected routes are installed. These observations point to a VPCS limitation, but do not prove its implementation cause. No non-guide router settings or extra PC addresses were introduced to work around it. The guide's required laptop tests of all three router addresses still require the physical Ethernet exercise.

The supplementary R3–Switch4 capture contains 20 ICMPv6 Echo Requests and 20 Echo Replies, 10 Neighbor Solicitations, 7 Neighbor Advertisements, 5 Router Advertisements, 190 Router Solicitations and 6 MLDv2 reports. The RA details and packet list are in `ipv6-router-advertisements.txt` and `ipv6-packets.tsv`. These GNS3-only captures do not replace the required Cloud-link captures.
