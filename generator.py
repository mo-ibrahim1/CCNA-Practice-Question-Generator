import hashlib
import math
import random
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple


DOMAINS = [
    "Network Fundamentals",
    "Network Access",
    "IP Connectivity",
    "IP Services",
    "Security Fundamentals",
    "Automation and Programmability",
]

DIFFICULTIES = ["easy", "medium", "hard"]


def _seed_to_int(seed: Optional[object]) -> int:
    if seed is None or seed == "":
        return random.randrange(0, 2**32)
    if isinstance(seed, (int, float)) and math.isfinite(seed):
        return int(seed) & 0xFFFFFFFF
    s = str(seed).encode("utf-8")
    return int.from_bytes(hashlib.sha256(s).digest()[:4], "big")


def _shuffle(rng: random.Random, items: List[str]) -> List[str]:
    out = list(items)
    rng.shuffle(out)
    return out


def _pick(rng: random.Random, items: List):
    return items[rng.randrange(0, len(items))]


def _prefix_to_mask(prefix: int) -> str:
    prefix = max(0, min(32, int(prefix)))
    bits = prefix
    octets = []
    for _ in range(4):
        take = max(0, min(8, bits))
        bits -= take
        octets.append(0 if take == 0 else 256 - (2 ** (8 - take)))
    return ".".join(str(x) for x in octets)


def _hosts_for_prefix(prefix: int) -> int:
    host_bits = 32 - int(prefix)
    if host_bits <= 1:
        return 0
    return (2 ** host_bits) - 2


def _number_distractors(rng: random.Random, correct: int, candidates: List[int]) -> List[int]:
    s = {correct}
    pool = list({c for c in candidates if isinstance(c, (int, float)) and c >= 0})
    rng.shuffle(pool)
    for n in pool:
        if len(s) >= 4:
            break
        s.add(int(n))
    while len(s) < 4:
        s.add(correct + rng.randrange(1, 12))
    out = list(s)[:4]
    rng.shuffle(out)
    return out


def _ip_to_int(ip: str) -> int:
    a, b, c, d = (int(x) for x in ip.split("."))
    return ((a & 0xFF) << 24) | ((b & 0xFF) << 16) | ((c & 0xFF) << 8) | (d & 0xFF)


def _int_to_ip(n: int) -> str:
    return ".".join(str((n >> s) & 0xFF) for s in (24, 16, 8, 0))


def _mask_int(prefix: int) -> int:
    prefix = max(0, min(32, int(prefix)))
    if prefix == 0:
        return 0
    return ((0xFFFFFFFF << (32 - prefix)) & 0xFFFFFFFF)


def _wildcard_from_prefix(prefix: int) -> str:
    w = (~_mask_int(prefix)) & 0xFFFFFFFF
    return _int_to_ip(w)


def _network_broadcast(ip: str, prefix: int) -> Tuple[str, str]:
    ipn = _ip_to_int(ip)
    m = _mask_int(prefix)
    net = ipn & m
    bcast = net | ((~m) & 0xFFFFFFFF)
    return _int_to_ip(net), _int_to_ip(bcast)


def _first_last_host(ip: str, prefix: int) -> Tuple[str, str]:
    net, bcast = _network_broadcast(ip, prefix)
    net_i = _ip_to_int(net)
    bcast_i = _ip_to_int(bcast)
    if bcast_i - net_i < 2:
        return net, bcast
    return _int_to_ip(net_i + 1), _int_to_ip(bcast_i - 1)


def _rand_private_ip(rng: random.Random) -> str:
    block = _pick(rng, ["10", "172", "192"])
    if block == "10":
        a = 10
        b = rng.randrange(0, 256)
        c = rng.randrange(0, 256)
    elif block == "172":
        a = 172
        b = rng.randrange(16, 32)
        c = rng.randrange(0, 256)
    else:
        a = 192
        b = 168
        c = rng.randrange(0, 256)
    d = rng.randrange(1, 255)
    return f"{a}.{b}.{c}.{d}"


def _rand_doc_ip(rng: random.Random) -> str:
    net = _pick(rng, [("192.0.2",), ("198.51.100",), ("203.0.113",)])
    a, b, c = (int(x) for x in net[0].split("."))
    d = rng.randrange(1, 255)
    return f"{a}.{b}.{c}.{d}"


def _four_unique(rng: random.Random, preferred: List[str], extras: List[str]) -> List[str]:
    out: List[str] = []
    for x in preferred:
        if x not in out:
            out.append(x)
    for x in extras:
        if len(out) >= 4:
            break
        if x not in out:
            out.append(x)
    while len(out) < 4:
        out.append(str(rng.randrange(1, 255)))
    rng.shuffle(out)
    return out[:4]


def _rand_iface(rng: random.Random) -> str:
    return _pick(rng, ["GigabitEthernet0/0", "GigabitEthernet0/1", "GigabitEthernet0/2", "GigabitEthernet1/0", "GigabitEthernet1/1"])


def _rand_mac(rng: random.Random) -> str:
    n = rng.randrange(0, 1 << 48)
    s = f"{n:012x}"
    return f"{s[0:4]}.{s[4:8]}.{s[8:12]}"


def _rand_hostname(rng: random.Random) -> str:
    return _pick(rng, ["R1", "R2", "R3", "R4", "SW1", "SW2", "SW3", "HQ-RTR", "BR1", "BR2"])


def _rand_vlan(rng: random.Random) -> int:
    # Favor common training VLANs but allow broad range for uniqueness.
    if rng.random() < 0.65:
        return int(_pick(rng, [10, 20, 30, 40, 50, 60, 70, 80, 90, 99, 100, 110, 200, 300]))
    return int(rng.randrange(2, 4095))


def _rand_tcpudp_port(rng: random.Random) -> int:
    return int(_pick(rng, [20, 21, 22, 23, 25, 49, 53, 67, 68, 69, 80, 110, 123, 143, 161, 443, 445, 514, 830]))


def _rand_doc_ipv6(rng: random.Random) -> str:
    # 2001:db8::/32 is documentation range.
    a = rng.randrange(0, 0xFFFF)
    b = rng.randrange(0, 0xFFFF)
    c = rng.randrange(1, 0xFFFF)
    d = rng.randrange(0, 0xFFFF)
    return f"2001:db8:{a:04x}:{b:04x}:{c:04x}:{d:04x}"


@dataclass(frozen=True)
class Template:
    category: str
    fn: Callable[[random.Random], Dict]


def _templates() -> List[Template]:
    t: List[Template] = []

    # Network Fundamentals
    def nf_subnet_hosts(rng: random.Random) -> Dict:
        prefix = _pick(rng, [24, 25, 26, 27, 28])
        usable = _hosts_for_prefix(prefix)
        choices = _number_distractors(rng, usable, [usable - 2, usable + 2, usable + 30, usable // 2, usable * 2, usable + 14])
        options = [str(x) for x in choices]
        return {
            "question": f"You are given an IPv4 subnet with prefix /{prefix}. How many usable host IP addresses are available?",
            "options": options,
            "correct_index": choices.index(usable),
            "difficulty": "easy" if prefix >= 27 else "medium",
        }

    def nf_ipv6_type(rng: random.Random) -> Dict:
        variants = [
            ("intended for communication only on the local link", "Link-local", ["Global unicast", "Unique local", "Anycast"]),
            ("routable on the public Internet", "Global unicast", ["Link-local", "Unique local", "Multicast"]),
            ("not publicly routable and typically used internally (fc00::/7)", "Unique local", ["Global unicast", "Link-local", "Anycast"]),
        ]
        q, correct, wrong = _pick(rng, variants)
        opts = _shuffle(rng, [correct] + wrong)[:4]
        return {
            "question": f"Which IPv6 address type is {q}?",
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "easy",
        }

    def nf_mac_learning(rng: random.Random) -> Dict:
        opts = _shuffle(rng, ["Source MAC", "Destination MAC", "EtherType", "FCS"])
        return {
            "question": "A switch builds its MAC address table by examining which Ethernet frame field on incoming frames?",
            "options": opts,
            "correct_index": opts.index("Source MAC"),
            "difficulty": "easy",
        }

    def nf_planes(rng: random.Random) -> Dict:
        opts = _shuffle(rng, ["Data plane", "Control plane", "Management plane", "Wireless plane"])
        return {
            "question": "Which plane is primarily responsible for forwarding traffic based on the routing table and switching table?",
            "options": opts,
            "correct_index": opts.index("Data plane"),
            "difficulty": "easy",
        }

    def nf_prefix_mask(rng: random.Random) -> Dict:
        prefix = _pick(rng, [8, 16, 20, 22, 24, 25, 26, 27, 28, 29, 30])
        correct = _prefix_to_mask(prefix)
        distract_prefixes = _shuffle(rng, list({max(0, min(32, prefix + d)) for d in (-2, -1, 1, 2, 3)}))
        distractors = [_prefix_to_mask(p) for p in distract_prefixes[:3]]
        opts = _shuffle(rng, [correct] + distractors)[:4]
        return {
            "question": f"Which subnet mask corresponds to prefix /{prefix}?",
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "easy" if prefix in (8, 16, 24) else "medium",
        }

    def nf_wildcard_mask(rng: random.Random) -> Dict:
        prefix = _pick(rng, [16, 20, 22, 24, 25, 26, 27, 28, 29])
        correct = _wildcard_from_prefix(prefix)
        distract = []
        for d in _shuffle(rng, [-3, -2, -1, 1, 2, 3]):
            p = max(0, min(32, prefix + d))
            distract.append(_wildcard_from_prefix(p))
            if len(distract) >= 3:
                break
        opts = _shuffle(rng, [correct] + distract)[:4]
        return {
            "question": f"What wildcard mask matches a /{prefix} network statement in OSPF?",
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "medium",
        }

    def nf_network_address(rng: random.Random) -> Dict:
        prefix = _pick(rng, [24, 25, 26, 27, 28])
        ip = _rand_private_ip(rng)
        net, bcast = _network_broadcast(ip, prefix)
        first, last = _first_last_host(ip, prefix)
        opts = _four_unique(rng, [net, bcast, first, ip], [last, _rand_private_ip(rng)])
        return {
            "question": f"A host has IP address {ip}/{prefix}. What is the network address?",
            "options": opts,
            "correct_index": opts.index(net),
            "difficulty": "medium",
        }

    def nf_broadcast_address(rng: random.Random) -> Dict:
        prefix = _pick(rng, [24, 25, 26, 27, 28])
        ip = _rand_private_ip(rng)
        net, bcast = _network_broadcast(ip, prefix)
        first, last = _first_last_host(ip, prefix)
        opts = _four_unique(rng, [bcast, net, last, ip], [first, _rand_private_ip(rng)])
        return {
            "question": f"A host is in subnet {net}/{prefix}. What is the broadcast address for this subnet?",
            "options": opts,
            "correct_index": opts.index(bcast),
            "difficulty": "medium",
        }

    def nf_same_subnet(rng: random.Random) -> Dict:
        prefix = _pick(rng, [24, 25, 26, 27])
        ip1 = _rand_private_ip(rng)
        net, bcast = _network_broadcast(ip1, prefix)
        net_i = _ip_to_int(net)
        bcast_i = _ip_to_int(bcast)
        same = rng.random() < 0.5
        if same and bcast_i - net_i >= 3:
            ip2 = _int_to_ip(rng.randrange(net_i + 1, bcast_i))
        else:
            other = _rand_private_ip(rng)
            other_net, _ = _network_broadcast(other, prefix)
            while other_net == net:
                other = _rand_private_ip(rng)
                other_net, _ = _network_broadcast(other, prefix)
            ip2 = other
        correct = "Yes" if same and _network_broadcast(ip2, prefix)[0] == net else "No"
        opts = _shuffle(rng, [correct, "Yes" if correct == "No" else "No", "Depends on DNS", "Only if the default gateway matches"])
        return {
            "question": f"Are hosts {ip1}/{prefix} and {ip2}/{prefix} in the same IPv4 subnet?",
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "medium",
        }

    def nf_min_prefix_for_hosts(rng: random.Random) -> Dict:
        required = _pick(rng, [14, 30, 50, 62, 100, 200, 500])
        candidates = [24, 25, 26, 27, 28]
        # find smallest subnet that can hold required hosts (largest prefix)
        valid = [p for p in candidates if _hosts_for_prefix(p) >= required]
        correct_prefix = max(valid) if valid else 24
        opts = _shuffle(rng, [f"/{p}" for p in candidates])
        return {
            "question": f"You need an IPv4 subnet that supports at least {required} usable hosts. Which prefix provides the smallest suitable subnet?",
            "options": opts,
            "correct_index": opts.index(f"/{correct_prefix}"),
            "difficulty": "medium",
        }

    def nf_private_ipv4(rng: random.Random) -> Dict:
        correct = _rand_private_ip(rng)
        wrong = [_rand_doc_ip(rng) for _ in range(6)]
        opts = _four_unique(rng, [correct], wrong)
        return {
            "question": "Which IPv4 address is in a private (RFC1918) range?",
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "easy",
        }

    def nf_duplex_mismatch(rng: random.Random) -> Dict:
        iface = _rand_iface(rng)
        collisions = rng.randrange(50, 5000)
        late = rng.randrange(1, 200)
        opts = _shuffle(
            rng,
            [
                "Duplex mismatch between the two ends of the link",
                "Incorrect default gateway on the host",
                "STP is blocking the port",
                "VLAN is not allowed on the trunk",
            ],
        )
        return {
            "question": (
                "A switch interface shows many collisions and late collisions:\n\n"
                f"SW1# show interfaces {iface}\n"
                f"  {collisions} collisions, {late} late collisions\n\n"
                "What is the most likely cause?"
            ),
            "options": opts,
            "correct_index": opts.index("Duplex mismatch between the two ends of the link"),
            "difficulty": "hard",
        }

    def nf_service_port(rng: random.Random) -> Dict:
        services = [
            ("SSH", "TCP", 22),
            ("Telnet", "TCP", 23),
            ("HTTP", "TCP", 80),
            ("HTTPS", "TCP", 443),
            ("DNS (query)", "UDP", 53),
            ("DHCP (server)", "UDP", 67),
            ("DHCP (client)", "UDP", 68),
            ("TFTP", "UDP", 69),
            ("NTP", "UDP", 123),
            ("SNMP", "UDP", 161),
            ("Syslog", "UDP", 514),
        ]
        name, proto, port = _pick(rng, services)
        correct = f"{proto}/{port}"
        wrong = []
        while len(wrong) < 6:
            n2, p2, po2 = _pick(rng, services)
            opt = f"{p2}/{po2}"
            if opt != correct and opt not in wrong:
                wrong.append(opt)
        opts = _four_unique(rng, [correct], wrong)
        return {
            "question": f"Your firewall must allow {name} traffic. Which transport protocol/port should be permitted?",
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "easy",
        }

    def nf_arp_lookup(rng: random.Random) -> Dict:
        host_ip = _rand_private_ip(rng)
        gw_ip = _rand_private_ip(rng)
        while gw_ip.split(".")[:3] == host_ip.split(".")[:3] and gw_ip == host_ip:
            gw_ip = _rand_private_ip(rng)
        host_mac = _rand_mac(rng)
        gw_mac = _rand_mac(rng)
        other_ip = _rand_private_ip(rng)
        other_mac = _rand_mac(rng)
        iface = _rand_iface(rng)
        opts = _shuffle(rng, [host_mac, gw_mac, other_mac, _rand_mac(rng)])
        return {
            "question": (
                "A router has the ARP table entry:\n\n"
                "R1# show ip arp\n"
                "Protocol  Address          Age (min)  Hardware Addr   Type   Interface\n"
                f"Internet  {host_ip:15}  2         {host_mac:14}  ARPA   {iface}\n"
                f"Internet  {gw_ip:15}  10        {gw_mac:14}  ARPA   {iface}\n"
                f"Internet  {other_ip:15}  0         {other_mac:14}  ARPA   {iface}\n\n"
                f"What is the MAC address for {gw_ip}?"
            ),
            "options": opts,
            "correct_index": opts.index(gw_mac),
            "difficulty": "medium",
        }

    t += [
        Template("Network Fundamentals", nf_subnet_hosts),
        Template("Network Fundamentals", nf_ipv6_type),
        Template("Network Fundamentals", nf_mac_learning),
        Template("Network Fundamentals", nf_planes),
        Template("Network Fundamentals", nf_prefix_mask),
        Template("Network Fundamentals", nf_wildcard_mask),
        Template("Network Fundamentals", nf_network_address),
        Template("Network Fundamentals", nf_broadcast_address),
        Template("Network Fundamentals", nf_same_subnet),
        Template("Network Fundamentals", nf_min_prefix_for_hosts),
        Template("Network Fundamentals", nf_private_ipv4),
        Template("Network Fundamentals", nf_duplex_mismatch),
        Template("Network Fundamentals", nf_service_port),
        Template("Network Fundamentals", nf_arp_lookup),
    ]

    # Network Access
    def na_trunk_allowed(rng: random.Random) -> Dict:
        missing = _pick(rng, [30, 40])
        allowed = "10,20" if missing == 30 else "10,20,30"
        opts = [
            f"`switchport trunk native vlan {missing}`",
            f"`switchport trunk allowed vlan add {missing}`",
            "`switchport mode access`",
            "`switchport nonegotiate`",
        ]
        return {
            "question": (
                f"A trunk link is up, but VLAN {missing} traffic is not passing. Output:\n\n"
                "SW1# show interfaces trunk\n"
                "Port        Mode         Encapsulation  Status        Native vlan\n"
                "Gi0/1       on           802.1q         trunking      1\n\n"
                "Port        Vlans allowed on trunk\n"
                f"Gi0/1       {allowed}\n\n"
                "Which action fixes the issue on SW1?"
            ),
            "options": opts,
            "correct_index": 1,
            "difficulty": "medium",
        }

    def na_vlan_membership(rng: random.Random) -> Dict:
        vlan = _pick(rng, [10, 20, 30])
        opts = ["`show ip interface brief`", "`show vlan brief`", "`show interfaces trunk`", f"`show spanning-tree vlan {vlan}`"]
        return {
            "question": "A PC cannot reach its default gateway on a switch access port. Which command most directly verifies the VLAN membership of the PC's access port?",
            "options": opts,
            "correct_index": 1,
            "difficulty": "easy",
        }

    def na_stp_role(rng: random.Random) -> Dict:
        vlan = _pick(rng, [10, 20, 30])
        opts = _shuffle(rng, ["Root", "Designated", "Alternate", "Disabled"])
        return {
            "question": (
                f"A switch shows:\n\nSW1# show spanning-tree vlan {vlan}\n"
                "  Interface           Role Sts\n"
                "  Gi0/1               Root FWD\n\n"
                f"What is the STP role of interface Gi0/1 for VLAN {vlan}?"
            ),
            "options": opts,
            "correct_index": opts.index("Root"),
            "difficulty": "medium",
        }

    def na_portfast_bpduguard(_rng: random.Random) -> Dict:
        opts = ["PortFast only", "BPDU Guard only", "PortFast with BPDU Guard", "Root Guard with Loop Guard"]
        return {
            "question": "You want access ports to transition to forwarding quickly but shut down if a switch is accidentally connected. Which feature combination best achieves this?",
            "options": opts,
            "correct_index": 2,
            "difficulty": "medium",
        }

    def na_show_trunk(_rng: random.Random) -> Dict:
        opts = ["`show interfaces status`", "`show interfaces trunk`", "`show cdp neighbors detail`", "`show mac address-table dynamic`"]
        return {
            "question": "Which command best verifies which VLANs are allowed on a trunk link?",
            "options": opts,
            "correct_index": 1,
            "difficulty": "easy",
        }

    def na_etherchannel_prevent(rng: random.Random) -> Dict:
        opts = _shuffle(
            rng,
            [
                "Member interface settings must match (speed/duplex, trunking, allowed VLANs)",
                "Port-channel numbers must match on both switches",
                "EtherChannel requires identical interface descriptions",
                "EtherChannel only works with routed ports",
            ],
        )
        return {
            "question": "An EtherChannel between two switches does not bundle. Which condition most commonly prevents the channel from forming?",
            "options": opts,
            "correct_index": opts.index("Member interface settings must match (speed/duplex, trunking, allowed VLANs)"),
            "difficulty": "hard",
        }

    def na_stp_root_election(rng: random.Random) -> Dict:
        vlan = _pick(rng, [10, 20, 30, 40, 99])
        pri_values = [24576, 28672, 32768, 36864, 40960]
        sw1_pri = _pick(rng, pri_values)
        sw2_pri = _pick(rng, pri_values)
        sw1_mac = _rand_mac(rng)
        sw2_mac = _rand_mac(rng)

        if sw1_pri < sw2_pri:
            correct = "SW1"
        elif sw2_pri < sw1_pri:
            correct = "SW2"
        else:
            correct = "SW1" if sw1_mac < sw2_mac else "SW2"

        opts = _shuffle(rng, [correct, "SW1" if correct == "SW2" else "SW2", "Neither; STP root is the default gateway", "Both; STP elects two root bridges"])
        return {
            "question": (
                f"For VLAN {vlan}, STP root is elected by the lowest Bridge ID (priority + MAC). Given:\n\n"
                f"SW1 priority {sw1_pri}, MAC {sw1_mac}\n"
                f"SW2 priority {sw2_pri}, MAC {sw2_mac}\n\n"
                "Which switch becomes the root bridge for VLAN "
                f"{vlan}?"
            ),
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "medium" if sw1_pri != sw2_pri else "hard",
        }

    def na_lacp_passive_passive(rng: random.Random) -> Dict:
        i1 = _rand_iface(rng)
        i2 = _rand_iface(rng)
        while i2 == i1:
            i2 = _rand_iface(rng)
        opts = ["`channel-group 1 mode active`", "`channel-group 1 mode on`", "`channel-group 1 mode desirable`", "`channel-group 1 mode auto`"]
        return {
            "question": (
                "You configure an EtherChannel using LACP, but it does not form. Both sides are configured as:\n\n"
                f"interface {i1}\n channel-group 1 mode passive\n"
                f"interface {i2}\n channel-group 1 mode passive\n\n"
                "Without changing the remote switch, which change on the local switch will form the channel using LACP?"
            ),
            "options": opts,
            "correct_index": 0,
            "difficulty": "hard",
        }

    def na_native_vlan_mismatch(rng: random.Random) -> Dict:
        native1 = _pick(rng, [1, 10, 20, 99])
        native2 = _pick(rng, [1, 10, 20, 99])
        while native2 == native1:
            native2 = _pick(rng, [1, 10, 20, 99])
        opts = _shuffle(
            rng,
            [
                "Untagged frames may be placed into different VLANs on each side of the trunk",
                "802.1Q drops all untagged frames on a trunk",
                "STP automatically fixes native VLAN mismatches",
                "The link automatically converts to an access port",
            ],
        )
        return {
            "question": (
                "CDP reports a native VLAN mismatch on a trunk link:\n\n"
                f"SW1 native VLAN: {native1}\n"
                f"SW2 native VLAN: {native2}\n\n"
                "What is the most likely impact if untagged frames are received on this trunk?"
            ),
            "options": opts,
            "correct_index": opts.index("Untagged frames may be placed into different VLANs on each side of the trunk"),
            "difficulty": "medium",
        }

    def na_wireless_band(rng: random.Random) -> Dict:
        scenario = _pick(
            rng,
            [
                ("You need higher throughput and less interference in an office with many APs.", "5 GHz"),
                ("You need maximum range through walls for a few legacy clients.", "2.4 GHz"),
            ],
        )
        prompt, correct = scenario
        opts = _shuffle(rng, [correct, "2.4 GHz" if correct == "5 GHz" else "5 GHz", "Both bands are identical", "Neither; Wi-Fi uses only 900 MHz"])
        return {
            "question": f"{prompt} Which Wi-Fi band is the best choice?",
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "easy",
        }

    def na_show_mac_on_interface(rng: random.Random) -> Dict:
        iface = _rand_iface(rng)
        opts = _shuffle(rng, [f"`show mac address-table interface {iface}`", "`show arp`", "`show ip route`", f"`show interfaces {iface} trunk`"])
        return {
            "question": f"Which command on a Cisco switch best displays MAC addresses learned on interface {iface}?",
            "options": opts,
            "correct_index": opts.index(f"`show mac address-table interface {iface}`"),
            "difficulty": "easy",
        }

    def na_voice_vlan(rng: random.Random) -> Dict:
        access_vlan = _pick(rng, [10, 20, 30, 40])
        voice_vlan = _pick(rng, [110, 120, 130, 140])
        iface = _rand_iface(rng)
        correct = f"VLAN {voice_vlan}"
        opts = _shuffle(
            rng,
            [correct, f"VLAN {access_vlan}", "VLAN 1 (native VLAN)", "No VLAN; voice traffic is untagged"],
        )
        return {
            "question": (
                "A switchport is configured for an IP phone with a PC connected through the phone:\n\n"
                f"interface {iface}\n"
                " switchport mode access\n"
                f" switchport access vlan {access_vlan}\n"
                f" switchport voice vlan {voice_vlan}\n\n"
                "Which VLAN is used for the IP phone voice traffic?"
            ),
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "medium",
        }

    def na_port_security_sticky(rng: random.Random) -> Dict:
        iface = _rand_iface(rng)
        correct = "The switch dynamically learns MAC addresses and adds them to the running configuration as secure MACs"
        opts = _shuffle(
            rng,
            [
                correct,
                "The switch encrypts MAC addresses in the CAM table",
                "The switch only permits the first packet from each MAC address",
                "The port becomes a trunk if multiple MAC addresses are learned",
            ],
        )
        return {
            "question": (
                "You configure port security with sticky learning:\n\n"
                f"interface {iface}\n"
                " switchport mode access\n"
                " switchport port-security\n"
                " switchport port-security mac-address sticky\n\n"
                "What does sticky MAC learning do?"
            ),
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "medium",
        }

    def na_errdisable_recovery_bpduguard(rng: random.Random) -> Dict:
        iface = _rand_iface(rng)
        correct = "`errdisable recovery cause bpduguard`"
        opts = _shuffle(
            rng,
            [
                correct,
                "`spanning-tree bpduguard disable`",
                "`switchport nonegotiate`",
                "`no spanning-tree portfast`",
            ],
        )
        return {
            "question": (
                f"Interface {iface} is err-disabled due to BPDU Guard. You want the switch to automatically recover the port after the recovery interval.\n\n"
                "Which global configuration command enables automatic recovery for this cause?"
            ),
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "hard",
        }

    def na_lldp_vendor_neutral(rng: random.Random) -> Dict:
        opts = _shuffle(rng, ["CDP", "LLDP", "DTP", "VTP"])
        return {
            "question": "Which neighbor discovery protocol is IEEE standard and vendor-neutral?",
            "options": opts,
            "correct_index": opts.index("LLDP"),
            "difficulty": "easy",
        }

    def na_stp_root_port_from_output(rng: random.Random) -> Dict:
        vlan = _pick(rng, [10, 20, 30, 40, 99])
        ports = ["Gi0/1", "Gi0/2", "Gi0/3", "Gi0/4"]
        rng.shuffle(ports)
        rp = ports[0]
        costs = {ports[0]: 4, ports[1]: 19, ports[2]: 38, ports[3]: 100}
        sw = _rand_hostname(rng).replace("R", "SW")
        root_mac = _rand_mac(rng)
        local_mac = _rand_mac(rng)
        opts = _shuffle(rng, ports[:4])
        return {
            "question": (
                f"Given this STP output on {sw} for VLAN {vlan}:\n\n"
                f"{sw}# show spanning-tree vlan {vlan}\n"
                f"VLAN{vlan:04d}\n"
                f"  Root ID    Priority    24586\n"
                f"             Address     {root_mac}\n"
                f"  Bridge ID  Priority    32778\n"
                f"             Address     {local_mac}\n\n"
                "Interface        Role Sts Cost      Prio.Nbr Type\n"
                + "\n".join([f"{p:15} {'Root' if p==rp else 'Desg':4} FWD {costs[p]:9} 128.{i}   P2p" for i, p in enumerate(ports[:4], 1)])
                + "\n\nWhich interface is the root port?"
            ),
            "options": opts,
            "correct_index": opts.index(rp),
            "difficulty": "hard",
        }

    def na_etherchannel_summary_p_flag(_rng: random.Random) -> Dict:
        opts = _shuffle(_rng, ["Bundled in the port-channel", "Standby and not forwarding", "Suspended due to STP", "Port is operating as an access port"])
        return {
            "question": (
                "You run `show etherchannel summary` and see member interfaces marked with `(P)`.\n\n"
                "What does the `(P)` flag indicate?"
            ),
            "options": opts,
            "correct_index": opts.index("Bundled in the port-channel"),
            "difficulty": "medium",
        }

    def na_dtp_trunking_fix(rng: random.Random) -> Dict:
        iface = _rand_iface(rng)
        correct = "`switchport mode trunk`"
        opts = _shuffle(
            rng,
            [
                correct,
                "`switchport mode access`",
                "`switchport nonegotiate`",
                "`spanning-tree portfast`",
            ],
        )
        return {
            "question": (
                "A link between two switches should be a trunk, but it stays in access mode due to DTP negotiation.\n\n"
                f"Which command on interface {iface} forces the port to become a trunk regardless of negotiation?"
            ),
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "medium",
        }

    t += [
        Template("Network Access", na_trunk_allowed),
        Template("Network Access", na_vlan_membership),
        Template("Network Access", na_stp_role),
        Template("Network Access", na_portfast_bpduguard),
        Template("Network Access", na_show_trunk),
        Template("Network Access", na_etherchannel_prevent),
        Template("Network Access", na_stp_root_election),
        Template("Network Access", na_lacp_passive_passive),
        Template("Network Access", na_native_vlan_mismatch),
        Template("Network Access", na_wireless_band),
        Template("Network Access", na_show_mac_on_interface),
        Template("Network Access", na_voice_vlan),
        Template("Network Access", na_port_security_sticky),
        Template("Network Access", na_errdisable_recovery_bpduguard),
        Template("Network Access", na_lldp_vendor_neutral),
        Template("Network Access", na_stp_root_port_from_output),
        Template("Network Access", na_etherchannel_summary_p_flag),
        Template("Network Access", na_dtp_trunking_fix),
    ]

    # IP Connectivity
    def ic_route_code(rng: random.Random) -> Dict:
        net = _pick(rng, ["10.10.20.0/24", "172.20.40.0/24", "192.168.60.0/24"])
        via = _pick(rng, ["172.16.1.2", "10.0.0.2", "192.0.2.2"])
        opts = ["EIGRP", "OSPF", "RIP", "Static routing"]
        return {
            "question": f"A router has the routing table entry:\n\nO {net} [110/65] via {via}, 00:00:12, GigabitEthernet0/0\n\nWhich protocol installed this route?",
            "options": opts,
            "correct_index": 1,
            "difficulty": "easy",
        }

    def ic_static_route(rng: random.Random) -> Dict:
        dest = _pick(rng, ["10.20.0.0", "172.16.0.0", "192.168.200.0"])
        prefix = _pick(rng, [16, 20, 24])
        mask = _prefix_to_mask(prefix)
        next_hop = _pick(rng, ["172.16.12.2", "192.0.2.2", "198.51.100.2"])
        wrong_mask = _prefix_to_mask(min(30, prefix + 8))
        wrong_nh = _pick(rng, ["172.16.12.0", "192.0.2.0", "198.51.100.0"])
        opts = [
            f"`ip route {dest} {mask} {next_hop}`",
            f"`ip route {dest} {wrong_mask} {next_hop}`",
            f"`ip route {dest} {mask} {wrong_nh}`",
            f"`ip route {dest} {mask} GigabitEthernet0/0`",
        ]
        return {
            "question": f"You need a static route to reach {dest}/{prefix} via next hop {next_hop}. Which configuration is correct?",
            "options": opts,
            "correct_index": 0,
            "difficulty": "easy",
        }

    def ic_default_route_purpose(_rng: random.Random) -> Dict:
        opts = [
            "Advertise all routes to OSPF neighbors",
            "Provide a route for unknown destinations",
            "Prevent routing loops on the LAN",
            "Replace connected routes with lower AD",
        ]
        return {
            "question": "What is the primary purpose of a default route (0.0.0.0/0)?",
            "options": opts,
            "correct_index": 1,
            "difficulty": "easy",
        }

    def ic_longest_match(rng: random.Random) -> Dict:
        dest = _pick(rng, ["10.10.10.9", "10.10.10.10"])
        opts = ["192.0.2.2", "192.0.2.6", "192.0.2.10", "The packet is dropped due to overlapping routes"]
        return {
            "question": (
                f"A router receives a packet destined to {dest}. The routing table contains:\n\n"
                "10.10.0.0/16 via 192.0.2.2\n"
                "10.10.10.0/24 via 192.0.2.6\n"
                "10.10.10.8/30 via 192.0.2.10\n\n"
                "Which next hop is selected?"
            ),
            "options": opts,
            "correct_index": 2,
            "difficulty": "hard",
        }

    def ic_ospf_ad(_rng: random.Random) -> Dict:
        opts = ["90", "100", "110", "120"]
        return {
            "question": "What is the default administrative distance (AD) for OSPF routes on Cisco devices?",
            "options": opts,
            "correct_index": 2,
            "difficulty": "easy",
        }

    def ic_ospf_neighbor_timers(rng: random.Random) -> Dict:
        if_name = _pick(rng, ["GigabitEthernet0/0", "GigabitEthernet0/1"])
        ip = _pick(rng, ["172.16.0.1/24", "10.0.12.1/30"])
        opts = [
            "Different OSPF hello/dead timers",
            "Different OSPF process IDs",
            "Different interface bandwidth commands",
            "Different device hostnames",
        ]
        return {
            "question": (
                "Troubleshooting: R1 and R2 run OSPF on a shared Ethernet. Output on R1:\n\n"
                f"R1# show ip ospf interface {if_name.lower()}\n"
                f"{if_name} is up, line protocol is up\n"
                f"  Internet Address {ip}, Area 0\n"
                "  Timer intervals configured, Hello 10, Dead 40\n\n"
                "R1# show ip ospf neighbor\n\n<no output>\n\n"
                "R2 is in area 0 and has the correct IP subnet. Which mismatch would still prevent adjacency?"
            ),
            "options": opts,
            "correct_index": 0,
            "difficulty": "hard",
        }

    def ic_ipv6_unicast(_rng: random.Random) -> Dict:
        opts = ["`ipv6 unicast-routing`", "`ipv6 enable`", "`ip routing`", "`ipv6 dhcp server`"]
        return {
            "question": "Which command enables IPv6 routing globally on a Cisco router?",
            "options": opts,
            "correct_index": 0,
            "difficulty": "medium",
        }

    def ic_route_selection_ad(rng: random.Random) -> Dict:
        prefix = _pick(rng, ["172.16.0.0/16", "10.20.0.0/16", "192.168.0.0/16"])
        e_nh = _rand_private_ip(rng)
        o_nh = _rand_private_ip(rng)
        opts = _shuffle(
            rng,
            [
                "EIGRP route, because administrative distance is lower",
                "OSPF route, because metric is lower",
                "OSPF route, because it was learned last",
                "Both routes load-balance because the prefixes match",
            ],
        )
        return {
            "question": (
                f"A router has two routes to {prefix}:\n\n"
                f"D {prefix} [90/3072] via {e_nh}\n"
                f"O {prefix} [110/20] via {o_nh}\n\n"
                "Which route is installed in the routing table and why?"
            ),
            "options": opts,
            "correct_index": opts.index("EIGRP route, because administrative distance is lower"),
            "difficulty": "hard",
        }

    def ic_interface_status(rng: random.Random) -> Dict:
        iface = _rand_iface(rng)
        ip = _rand_private_ip(rng)
        status_case = _pick(rng, ["admin-down", "down-down", "up-up"])
        if status_case == "admin-down":
            status = "administratively down"
            proto = "down"
            correct = f"`no shutdown` on {iface}"
            wrong = ["Replace the Ethernet cable", "Configure a default route", "Enable DNS"]
            difficulty = "easy"
        elif status_case == "down-down":
            status = "down"
            proto = "down"
            correct = "Replace/repair cabling or check the far-end device"
            wrong = [f"`no shutdown` on {iface}", "Configure OSPF area 0", "Change the subnet mask to /32"]
            difficulty = "medium"
        else:
            status = "up"
            proto = "up"
            correct = "The interface is operational (Layer 1 and Layer 2 are up)"
            wrong = ["The interface is shutdown", "The interface is err-disabled", "The interface has no IP address"]
            difficulty = "easy"

        opts = _shuffle(rng, [correct] + wrong)
        return {
            "question": (
                "You check interface status:\n\n"
                "R1# show ip interface brief\n"
                "Interface              IP-Address      OK? Method Status                Protocol\n"
                f"{iface:22} {ip:14} YES manual {status:21} {proto}\n\n"
                "Which statement/action is the most appropriate based on this output?"
            ),
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": difficulty,
        }

    def ic_ospf_router_id(rng: random.Random) -> Dict:
        has_loopback = rng.random() < 0.6
        gi0 = _rand_private_ip(rng)
        gi1 = _rand_private_ip(rng)
        lo0 = _rand_private_ip(rng) if has_loopback else None
        if has_loopback:
            correct = lo0
            opts = _shuffle(rng, [lo0, gi0, gi1, _rand_private_ip(rng)])
            question = (
                "OSPF chooses the router ID based on the highest loopback IP (if present), otherwise the highest active interface IP.\n\n"
                "Given these interface addresses (all up/up):\n\n"
                f"Loopback0: {lo0}\n"
                f"GigabitEthernet0/0: {gi0}\n"
                f"GigabitEthernet0/1: {gi1}\n\n"
                "Which router ID will OSPF use?"
            )
        else:
            correct = max(gi0, gi1, key=lambda x: _ip_to_int(x))
            other = gi1 if correct == gi0 else gi0
            opts = _shuffle(rng, [correct, other, _rand_private_ip(rng), "It is chosen randomly each time the router reboots"])
            question = (
                "No loopback interfaces exist. Both interfaces are up/up:\n\n"
                f"GigabitEthernet0/0: {gi0}\n"
                f"GigabitEthernet0/1: {gi1}\n\n"
                "Which router ID will OSPF use?"
            )
        return {
            "question": question,
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "hard" if not has_loopback else "medium",
        }

    def ic_ospf_network_statement(rng: random.Random) -> Dict:
        area = _pick(rng, [0, 10, 20])
        prefix = _pick(rng, [24, 25, 26, 27])
        ip = _rand_private_ip(rng)
        net, _ = _network_broadcast(ip, prefix)
        wildcard = _wildcard_from_prefix(prefix)
        wrong_wildcard = _wildcard_from_prefix(_pick(rng, [24, 25, 26, 27, 28, 29]))
        if wrong_wildcard == wildcard:
            wrong_wildcard = _wildcard_from_prefix(prefix + 1 if prefix < 30 else prefix - 1)
        wrong_net, _ = _network_broadcast(_rand_private_ip(rng), prefix)
        while wrong_net == net:
            wrong_net, _ = _network_broadcast(_rand_private_ip(rng), prefix)

        correct = f"`network {net} {wildcard} area {area}`"
        opts = _shuffle(
            rng,
            [
                correct,
                f"`network {net} {wrong_wildcard} area {area}`",
                f"`network {wrong_net} {wildcard} area {area}`",
                f"`network {net} {wildcard} area {0 if area != 0 else 10}`",
            ],
        )
        return {
            "question": f"Interface GigabitEthernet0/0 has IP {ip}/{prefix}. Which OSPF network statement enables OSPF on this interface in area {area}?",
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "medium",
        }

    def ic_ipv6_default_route(rng: random.Random) -> Dict:
        nh = _pick(rng, ["2001:db8:0:1::1", "2001:db8:100::1", "fe80::1"])
        opts = _shuffle(
            rng,
            [
                f"`ipv6 route ::/0 {nh}`",
                f"`ip route ::/0 {nh}`",
                f"`ipv6 route 0.0.0.0/0 {nh}`",
                f"`ipv6 default-gateway {nh}`",
            ],
        )
        return {
            "question": "Which command correctly configures an IPv6 default route on a Cisco router?",
            "options": opts,
            "correct_index": opts.index(f"`ipv6 route ::/0 {nh}`"),
            "difficulty": "medium",
        }

    def ic_ospf_exstart_mtu_mismatch(rng: random.Random) -> Dict:
        iface = _rand_iface(rng)
        neigh_ip = _rand_doc_ip(rng)
        rid = _rand_private_ip(rng)
        correct = "MTU mismatch between the two OSPF neighbors"
        opts = _shuffle(
            rng,
            [
                correct,
                "Hello/dead timer mismatch",
                "OSPF area mismatch",
                "OSPF authentication mismatch",
            ],
        )
        return {
            "question": (
                "Troubleshooting: OSPF neighbors are stuck and never reach FULL. Output:\n\n"
                "R1# show ip ospf neighbor\n"
                "Neighbor ID     Pri   State           Dead Time   Address         Interface\n"
                f"{rid:13} 1     EXSTART/DR      00:00:34    {neigh_ip:14} {iface}\n\n"
                "R1# show logging | include OSPF\n"
                f"%OSPF-4-MTU_MISMATCH: MTU mismatch detected on {iface} with neighbor {rid}\n\n"
                "What is the most likely cause?"
            ),
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "hard",
        }

    def ic_ospf_passive_interface_default(rng: random.Random) -> Dict:
        iface = _rand_iface(rng)
        area = _pick(rng, [0, 10, 20])
        ip = _rand_private_ip(rng)
        prefix = _pick(rng, [24, 25, 26])
        net, _ = _network_broadcast(ip, prefix)
        wildcard = _wildcard_from_prefix(prefix)
        correct = f"`no passive-interface {iface}`"
        opts = _shuffle(
            rng,
            [
                correct,
                f"`passive-interface {iface}`",
                f"`network {net} {wildcard} area {area}`",
                "`clear ip ospf process`",
            ],
        )
        return {
            "question": (
                "Troubleshooting: R1 and R2 share an Ethernet segment, but no OSPF neighbors form.\n\n"
                "R1 config:\n\n"
                "router ospf 1\n"
                " passive-interface default\n"
                f" network {net} {wildcard} area {area}\n\n"
                f"Which command on R1 enables OSPF hellos on interface {iface}?"
            ),
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "hard",
        }

    def ic_floating_static_route(rng: random.Random) -> Dict:
        prefix = _pick(rng, [24, 25, 26])
        ip = _rand_private_ip(rng)
        net, _ = _network_broadcast(ip, prefix)
        mask = _prefix_to_mask(prefix)
        nh = _rand_doc_ip(rng)
        wrong_ad = _pick(rng, [1, 5, 10, 50, 250])
        correct_ad = 200
        if wrong_ad == correct_ad:
            wrong_ad = 1
        correct = f"`ip route {net} {mask} {nh} {correct_ad}`"
        opts = _shuffle(
            rng,
            [
                correct,
                f"`ip route {net} {mask} {nh} {wrong_ad}`",
                f"`ip route {net} {mask} {nh}`",
                f"`ip route 0.0.0.0 0.0.0.0 {nh} {correct_ad}`",
            ],
        )
        return {
            "question": (
                f"You want a backup (floating) static route to {net}/{prefix} that is used only if the dynamic route is lost.\n\n"
                "Which static route command accomplishes this by using a higher administrative distance?"
            ),
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "medium",
        }

    t += [
        Template("IP Connectivity", ic_route_code),
        Template("IP Connectivity", ic_static_route),
        Template("IP Connectivity", ic_default_route_purpose),
        Template("IP Connectivity", ic_longest_match),
        Template("IP Connectivity", ic_ospf_ad),
        Template("IP Connectivity", ic_ospf_neighbor_timers),
        Template("IP Connectivity", ic_ipv6_unicast),
        Template("IP Connectivity", ic_route_selection_ad),
        Template("IP Connectivity", ic_interface_status),
        Template("IP Connectivity", ic_ospf_router_id),
        Template("IP Connectivity", ic_ospf_network_statement),
        Template("IP Connectivity", ic_ipv6_default_route),
        Template("IP Connectivity", ic_ospf_exstart_mtu_mismatch),
        Template("IP Connectivity", ic_ospf_passive_interface_default),
        Template("IP Connectivity", ic_floating_static_route),
    ]

    # IP Services
    def is_dhcp(_rng: random.Random) -> Dict:
        opts = ["DNS", "DHCP", "NTP", "SNMP"]
        return {
            "question": "Which protocol is used to automatically assign IP addresses and other parameters (like DNS server) to hosts?",
            "options": opts,
            "correct_index": 1,
            "difficulty": "easy",
        }

    def is_dns_symptom(rng: random.Random) -> Dict:
        domain = _pick(rng, ["www.example.com", "portal.company.test", "intranet.corp.local"])
        ip = _pick(rng, ["8.8.8.8", "1.1.1.1", "9.9.9.9"])
        opts = ["DHCP", "DNS", "NTP", "TFTP"]
        return {
            "question": f"A user can ping {ip} but cannot open {domain}. Which service is most likely misconfigured?",
            "options": opts,
            "correct_index": 1,
            "difficulty": "easy",
        }

    def is_pat(_rng: random.Random) -> Dict:
        opts = ["Static NAT", "Dynamic NAT (pool)", "PAT (overload)", "Twice NAT"]
        return {
            "question": (
                "A router has:\n\n"
                "interface GigabitEthernet0/0\n ip nat inside\n!\n"
                "interface GigabitEthernet0/1\n ip nat outside\n!\n"
                "ip nat inside source list 10 interface GigabitEthernet0/1 overload\n\n"
                "What NAT type is being used?"
            ),
            "options": opts,
            "correct_index": 2,
            "difficulty": "medium",
        }

    def is_dhcp_relay(rng: random.Random) -> Dict:
        vlan = _pick(rng, [10, 20, 30, 40])
        opts = [
            "The router's WAN interface toward the DHCP server",
            "The router interface (or SVI) that receives the client DHCP broadcasts in that VLAN",
            "All router interfaces in the OSPF area",
            "The switch trunk port carrying the VLAN",
        ]
        return {
            "question": f"A router is acting as a DHCP relay for VLAN {vlan}. Where should the ip helper-address command be applied?",
            "options": opts,
            "correct_index": 1,
            "difficulty": "medium",
        }

    def is_qos_voice(_rng: random.Random) -> Dict:
        opts = ["Best-effort forwarding", "Priority queuing for voice", "Random early detection for voice", "Traffic shaping on the LAN access port only"]
        return {
            "question": "During peak hours, voice calls sound choppy. Which QoS mechanism is most appropriate to reduce delay and jitter for voice traffic?",
            "options": opts,
            "correct_index": 1,
            "difficulty": "hard",
        }

    def is_dhcp_exclusion_first_lease(rng: random.Random) -> Dict:
        subnet = f"192.168.{rng.randrange(1, 255)}.0"
        prefix = 24
        start_excl = _pick(rng, [1, 2, 10])
        end_excl = _pick(rng, [10, 20, 30, 50])
        if end_excl <= start_excl:
            end_excl = start_excl + 10
        first_lease = f"192.168.{subnet.split('.')[2]}.{end_excl + 1}"
        opts = _shuffle(
            rng,
            [
                first_lease,
                f"192.168.{subnet.split('.')[2]}.1",
                f"192.168.{subnet.split('.')[2]}.{end_excl}",
                f"192.168.{subnet.split('.')[2]}.254",
            ],
        )
        return {
            "question": (
                "A router provides DHCP for a LAN. Configuration:\n\n"
                f"`ip dhcp excluded-address 192.168.{subnet.split('.')[2]}.{start_excl} 192.168.{subnet.split('.')[2]}.{end_excl}`\n"
                "`ip dhcp pool USERS`\n"
                f" `network {subnet} 255.255.255.0`\n"
                f" `default-router 192.168.{subnet.split('.')[2]}.1`\n\n"
                "What is the first IP address the DHCP server can allocate?"
            ),
            "options": opts,
            "correct_index": opts.index(first_lease),
            "difficulty": "medium",
        }

    def is_ntp_command(rng: random.Random) -> Dict:
        server = _rand_doc_ip(rng)
        correct = f"`ntp server {server}`"
        opts = _shuffle(
            rng,
            [
                correct,
                f"`ntp peer {server}`",
                f"`logging host {server}`",
                f"`clock set 12:00:00 15 FEB 2026`",
            ],
        )
        return {
            "question": "Which command configures a Cisco router to synchronize time with an NTP server?",
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "easy",
        }

    def is_syslog_severity(rng: random.Random) -> Dict:
        mapping = _pick(
            rng,
            [
                ("emergencies", 0),
                ("alerts", 1),
                ("critical", 2),
                ("errors", 3),
                ("warnings", 4),
                ("notifications", 5),
                ("informational", 6),
                ("debugging", 7),
            ],
        )
        name, level = mapping
        choices = _shuffle(rng, [str(level), str((level + 1) % 8), str((level + 2) % 8), str((level + 4) % 8)])
        return {
            "question": f"Which syslog severity level number corresponds to {name}?",
            "options": choices,
            "correct_index": choices.index(str(level)),
            "difficulty": "medium",
        }

    def is_snmp_secure(_rng: random.Random) -> Dict:
        opts = _shuffle(_rng, ["SNMPv1", "SNMPv2c", "SNMPv3", "NetFlow"])
        return {
            "question": "Which protocol/version provides secure SNMP communication with authentication and encryption?",
            "options": opts,
            "correct_index": opts.index("SNMPv3"),
            "difficulty": "easy",
        }

    def is_nat_translation_fields(rng: random.Random) -> Dict:
        inside_local = _rand_private_ip(rng)
        inside_global = _rand_doc_ip(rng)
        outside = _rand_doc_ip(rng)
        port_in = rng.randrange(1024, 65000)
        port_out = 443
        opts = _shuffle(rng, [inside_local, inside_global, outside, "It cannot be determined from this output"])
        return {
            "question": (
                "You run `show ip nat translations` and see:\n\n"
                "Pro  Inside global         Inside local          Outside local        Outside global\n"
                f"tcp  {inside_global}:{port_in:<5}      {inside_local}:{port_in:<5}      {outside}:{port_out:<5}      {outside}:{port_out}\n\n"
                "Which address is the inside local address?"
            ),
            "options": opts,
            "correct_index": opts.index(inside_local),
            "difficulty": "hard",
        }

    def is_dhcp_helper_address_command(rng: random.Random) -> Dict:
        vlan = _rand_vlan(rng)
        server = _rand_doc_ip(rng)
        iface = f"GigabitEthernet0/0.{vlan}"
        correct = f"`ip helper-address {server}`"
        opts = _shuffle(
            rng,
            [
                correct,
                f"`ip dhcp relay address {server}`",
                f"`ip default-gateway {server}`",
                "`service dhcp`",
            ],
        )
        return {
            "question": (
                f"Clients in VLAN {vlan} cannot get DHCP addresses because the DHCP server ({server}) is on a different subnet.\n\n"
                f"Which interface command on {iface} forwards DHCP broadcasts to the server?"
            ),
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "medium",
        }

    def is_nat_mark_inside_interface(rng: random.Random) -> Dict:
        inside_iface = _rand_iface(rng)
        outside_iface = _rand_iface(rng)
        while outside_iface == inside_iface:
            outside_iface = _rand_iface(rng)
        inside_net = _network_broadcast(_rand_private_ip(rng), 24)[0]
        pub_nh = _rand_doc_ip(rng)
        correct = "`ip nat inside`"
        opts = _shuffle(
            rng,
            [
                correct,
                "`ip nat outside`",
                f"`ip route 0.0.0.0 0.0.0.0 {pub_nh}`",
                "`ip virtual-reassembly`",
            ],
        )
        return {
            "question": (
                "Troubleshooting: PAT is configured but no translations are created.\n\n"
                "Config snippet:\n\n"
                f"interface {inside_iface}\n ip address {inside_net[:-1]}1 255.255.255.0\n!\n"
                f"interface {outside_iface}\n ip address {pub_nh} 255.255.255.252\n!\n"
                f"access-list 10 permit {inside_net} 0.0.0.255\n"
                f"ip nat inside source list 10 interface {outside_iface} overload\n\n"
                f"Which command must be added under interface {inside_iface} for NAT to work?"
            ),
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "hard",
        }

    def is_show_ntp_associations_peer(rng: random.Random) -> Dict:
        s1 = _pick(rng, ["192.0.2.10", "198.51.100.10", "203.0.113.10"])
        s2 = _pick(rng, ["192.0.2.20", "198.51.100.20", "203.0.113.20"])
        while s2 == s1:
            s2 = _pick(rng, ["192.0.2.20", "198.51.100.20", "203.0.113.20"])
        peer = _pick(rng, [s1, s2])
        opts = _shuffle(rng, [s1, s2, "None (unsynchronized)", "It cannot be determined"])
        line_peer = "*" if peer == s1 else " "
        line_other = "*" if peer == s2 else " "
        return {
            "question": (
                "You run `show ntp associations`:\n\n"
                "  address         ref clock       st   when   poll reach  delay  offset   disp\n"
                f"{line_peer}{s1:15} .INIT.          16     3     64    1   0.000   0.000  16000\n"
                f"{line_other}{s2:15} 192.0.2.1        2     4     64  377   0.250  -0.123    1.234\n\n"
                "Which NTP server is the current system peer (synchronized source)?"
            ),
            "options": opts,
            "correct_index": opts.index(peer),
            "difficulty": "hard",
        }

    def is_hsrp_virtual_ip_from_show(rng: random.Random) -> Dict:
        iface = _rand_iface(rng)
        vip = _rand_doc_ip(rng)
        active = _rand_doc_ip(rng)
        standby = _rand_doc_ip(rng)
        while standby == active:
            standby = _rand_doc_ip(rng)
        opts = _shuffle(rng, [vip, active, standby, _rand_doc_ip(rng)])
        return {
            "question": (
                "You run `show standby brief` and see:\n\n"
                "Interface   Grp  Pri P State   Active          Standby         Virtual IP\n"
                f"{iface:11} 1    110 P Active  {active:14} {standby:14} {vip}\n\n"
                "What is the HSRP virtual IP address?"
            ),
            "options": opts,
            "correct_index": opts.index(vip),
            "difficulty": "medium",
        }

    t += [
        Template("IP Services", is_dhcp),
        Template("IP Services", is_dns_symptom),
        Template("IP Services", is_pat),
        Template("IP Services", is_dhcp_relay),
        Template("IP Services", is_qos_voice),
        Template("IP Services", is_dhcp_exclusion_first_lease),
        Template("IP Services", is_ntp_command),
        Template("IP Services", is_syslog_severity),
        Template("IP Services", is_snmp_secure),
        Template("IP Services", is_nat_translation_fields),
        Template("IP Services", is_dhcp_helper_address_command),
        Template("IP Services", is_nat_mark_inside_interface),
        Template("IP Services", is_show_ntp_associations_peer),
        Template("IP Services", is_hsrp_virtual_ip_from_show),
    ]

    # Security Fundamentals
    def sf_dhcp_snooping(_rng: random.Random) -> Dict:
        opts = ["PortFast", "DHCP snooping", "DTP", "UDLD"]
        return {
            "question": "A host on an access port is not getting an IP address from DHCP. Which switch feature, if misconfigured, would most likely prevent a DHCP OFFER from reaching the client?",
            "options": opts,
            "correct_index": 1,
            "difficulty": "medium",
        }

    def sf_portsec_max(_rng: random.Random) -> Dict:
        opts = ["`switchport port-security aging time`", "`switchport port-security maximum`", "`switchport port-security violation protect`", "`switchport port-security mac-address sticky`"]
        return {
            "question": "Which port-security setting most directly limits the number of learned MAC addresses?",
            "options": opts,
            "correct_index": 1,
            "difficulty": "medium",
        }

    def sf_portsec_shutdown(_rng: random.Random) -> Dict:
        opts = ["protect", "restrict", "shutdown", "monitor"]
        return {
            "question": "A switch reports a port-security violation and the interface is err-disabled. Which port-security violation mode most commonly causes this?",
            "options": opts,
            "correct_index": 2,
            "difficulty": "medium",
        }

    def sf_wlan_8021x(_rng: random.Random) -> Dict:
        opts = ["WEP", "WPA2-PSK", "WPA2-Enterprise (802.1X)", "Open authentication with captive portal"]
        return {
            "question": "Which wireless security method provides the strongest protection for an enterprise WLAN within the CCNA scope?",
            "options": opts,
            "correct_index": 2,
            "difficulty": "medium",
        }

    def sf_acl_https(_rng: random.Random) -> Dict:
        dst = "203.0.113.10"
        opts = [
            "`access-list 101 permit tcp 10.5.5.0 0.0.0.255 host 203.0.113.10 eq 443`",
            "`access-list 101 permit udp 10.5.5.0 0.0.0.255 host 203.0.113.10 eq 443`",
            "`access-list 101 permit ip 10.5.5.0 0.0.0.255 host 203.0.113.10`",
            "`access-list 101 permit tcp host 203.0.113.10 10.5.5.0 0.0.0.255 eq 443`",
        ]
        return {
            "question": f"You need to permit only HTTPS from 10.5.5.0/24 to a server at {dst}. Which ACL entry best matches the permit requirement?",
            "options": opts,
            "correct_index": 0,
            "difficulty": "medium",
        }

    def sf_ssh(_rng: random.Random) -> Dict:
        opts = ["Telnet", "SSH", "HTTP", "TFTP"]
        return {
            "question": "Which protocol provides secure, encrypted remote CLI access to network devices?",
            "options": opts,
            "correct_index": 1,
            "difficulty": "easy",
        }

    def sf_standard_acl(_rng: random.Random) -> Dict:
        opts = [
            "Standard ACLs can match TCP/UDP ports",
            "Standard ACLs can only filter based on destination IP",
            "Standard ACLs can only filter based on source IP",
            "Standard ACLs automatically permit established sessions",
        ]
        return {
            "question": "Which statement about standard ACLs is true?",
            "options": opts,
            "correct_index": 2,
            "difficulty": "medium",
        }

    def sf_ssh_missing(_rng: random.Random) -> Dict:
        opts = ["`ip domain-name` is missing", "`service password-encryption` is missing", "`banner motd` is missing", "`logging buffered` is missing"]
        return {
            "question": (
                "A router has:\n\n"
                "line vty 0 4\n transport input ssh\n login local\n\n"
                "IP connectivity is confirmed, but SSH login fails after you enter the username. Which missing configuration is the most likely cause (assuming no user accounts exist yet)?"
            ),
            "options": opts,
            "correct_index": 0,
            "difficulty": "hard",
        }

    def sf_acl_implicit_deny(rng: random.Random) -> Dict:
        src = f"10.{rng.randrange(0, 256)}.{rng.randrange(0, 256)}.0"
        opts = _shuffle(
            rng,
            [
                "Traffic is denied because of the implicit `deny any` at the end of the ACL",
                "Traffic is permitted because ACLs have an implicit `permit any`",
                "Traffic is permitted only for TCP established sessions",
                "Traffic is NATed to the interface address",
            ],
        )
        return {
            "question": (
                "A router has this ACL:\n\n"
                f"`access-list 1 permit {src} 0.0.0.255`\n\n"
                "What happens to traffic that does NOT match this ACL?"
            ),
            "options": opts,
            "correct_index": opts.index("Traffic is denied because of the implicit `deny any` at the end of the ACL"),
            "difficulty": "medium",
        }

    def sf_dhcp_snooping_trust(rng: random.Random) -> Dict:
        uplink = _pick(rng, ["Gi0/1", "Gi0/2", "Gi1/0"])
        access = _pick(rng, ["Gi0/10", "Gi0/11", "Gi0/12"])
        correct = f"Trust the uplink interface ({uplink}) toward the DHCP server/distribution switch"
        opts = _shuffle(
            rng,
            [
                correct,
                f"Trust the access interface ({access}) connected to clients",
                "Trust all access ports to improve performance",
                "Disable DHCP snooping on the VLAN",
            ],
        )
        return {
            "question": (
                "You enable DHCP snooping to prevent rogue DHCP servers. One uplink carries DHCP server responses, and client PCs connect on access ports.\n\n"
                f"Which interface should be configured as a DHCP snooping trusted port?\n\n"
                f"Uplink: {uplink}\n"
                f"Access: {access}"
            ),
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "medium",
        }

    def sf_dai_purpose(rng: random.Random) -> Dict:
        opts = _shuffle(
            rng,
            [
                "Prevents ARP spoofing/poisoning on a VLAN by validating ARP packets",
                "Prevents IP address exhaustion by limiting DHCP requests",
                "Encrypts switch-to-switch trunks using 802.1AE",
                "Automatically blocks MAC flooding attacks by rate-limiting CAM entries",
            ],
        )
        return {
            "question": "What is the primary purpose of Dynamic ARP Inspection (DAI)?",
            "options": opts,
            "correct_index": opts.index("Prevents ARP spoofing/poisoning on a VLAN by validating ARP packets"),
            "difficulty": "hard",
        }

    def sf_ssh_requires_keys(rng: random.Random) -> Dict:
        domain = _pick(rng, ["lab.local", "corp.example", "training.local"])
        user = _pick(rng, ["netadmin", "ops", "cisco"])
        opts = _shuffle(
            rng,
            [
                "`crypto key generate rsa modulus 2048`",
                "`service password-encryption`",
                "`cdp run`",
                "`ip routing`",
            ],
        )
        return {
            "question": (
                "A router is configured for SSH on the VTY lines:\n\n"
                f"`ip domain-name {domain}`\n"
                f"`username {user} secret <redacted>`\n"
                "`line vty 0 4`\n"
                " `transport input ssh`\n"
                " `login local`\n\n"
                "SSH still fails because the SSH server is not enabled. Which additional command is required?"
            ),
            "options": opts,
            "correct_index": opts.index("`crypto key generate rsa modulus 2048`"),
            "difficulty": "hard",
        }

    def sf_extended_acl_placement(rng: random.Random) -> Dict:
        src_host = _rand_private_ip(rng)
        dst_srv = _rand_doc_ip(rng)
        inside = _rand_iface(rng)
        outside = _rand_iface(rng)
        while outside == inside:
            outside = _rand_iface(rng)
        correct = f"Apply the extended ACL inbound on {inside} (closest to the source)"
        opts = _shuffle(
            rng,
            [
                correct,
                f"Apply the extended ACL outbound on {inside}",
                f"Apply the extended ACL inbound on {outside} (closest to the destination)",
                f"Apply the extended ACL outbound on {outside}",
            ],
        )
        return {
            "question": (
                "You must block HTTPS traffic from a single inside host to an Internet server with minimal impact.\n\n"
                f"Source host: {src_host}\n"
                f"Destination server: {dst_srv} (TCP/443)\n"
                f"Inside interface: {inside}\n"
                f"Outside interface: {outside}\n\n"
                "Where should you apply the extended ACL?"
            ),
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "hard",
        }

    def sf_ssh_force_version2(_rng: random.Random) -> Dict:
        opts = ["`ip ssh version 2`", "`transport input ssh`", "`login local`", "`service password-encryption`"]
        return {
            "question": "Which global configuration command forces a Cisco device to use SSH version 2 only?",
            "options": opts,
            "correct_index": 0,
            "difficulty": "medium",
        }

    def sf_port_security_violation_restrict(rng: random.Random) -> Dict:
        iface = _rand_iface(rng)
        correct = "Drops traffic from unauthorized MACs and increments the violation counter (interface stays up)"
        opts = _shuffle(
            rng,
            [
                correct,
                "Err-disables the port and requires manual recovery",
                "Permits all traffic but logs a message only",
                "Converts the interface to a trunk to isolate the host",
            ],
        )
        return {
            "question": (
                "Port-security is configured with a violation mode of `restrict`:\n\n"
                f"interface {iface}\n"
                " switchport mode access\n"
                " switchport port-security\n"
                " switchport port-security violation restrict\n\n"
                "What happens when an unauthorized MAC address is learned?"
            ),
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "medium",
        }

    t += [
        Template("Security Fundamentals", sf_dhcp_snooping),
        Template("Security Fundamentals", sf_portsec_max),
        Template("Security Fundamentals", sf_portsec_shutdown),
        Template("Security Fundamentals", sf_wlan_8021x),
        Template("Security Fundamentals", sf_acl_https),
        Template("Security Fundamentals", sf_ssh),
        Template("Security Fundamentals", sf_standard_acl),
        Template("Security Fundamentals", sf_ssh_missing),
        Template("Security Fundamentals", sf_acl_implicit_deny),
        Template("Security Fundamentals", sf_dhcp_snooping_trust),
        Template("Security Fundamentals", sf_dai_purpose),
        Template("Security Fundamentals", sf_ssh_requires_keys),
        Template("Security Fundamentals", sf_extended_acl_placement),
        Template("Security Fundamentals", sf_ssh_force_version2),
        Template("Security Fundamentals", sf_port_security_violation_restrict),
    ]

    # Automation and Programmability
    def ap_rest(_rng: random.Random) -> Dict:
        opts = ["REST", "SNMPv2c", "Telnet", "TFTP"]
        return {
            "question": "Which API style commonly uses HTTP methods like GET, POST, PUT, and DELETE and often exchanges JSON payloads?",
            "options": opts,
            "correct_index": 0,
            "difficulty": "easy",
        }

    def ap_netconf(_rng: random.Random) -> Dict:
        opts = ["NETCONF", "FTP", "CDP", "LLDP"]
        return {
            "question": "Which technology is used to securely manage and retrieve device configuration/state data using a data model (often YANG) over SSH?",
            "options": opts,
            "correct_index": 0,
            "difficulty": "medium",
        }

    def ap_json_status(rng: random.Random) -> Dict:
        iface = _pick(rng, ["GigabitEthernet0/1", "GigabitEthernet0/2", "GigabitEthernet1/0"])
        opts = [
            "The interface is shutdown",
            "The interface is enabled but has a physical/link problem",
            "The interface is in err-disabled state due to security",
            "The interface is up/up and passing traffic",
        ]
        return {
            "question": (
                "A network automation script receives JSON:\n\n"
                "{\n"
                f'  "interface": "{iface}",\n'
                '  "admin_status": "up",\n'
                '  "oper_status": "down"\n'
                "}\n\n"
                "Which statement is the best interpretation?"
            ),
            "options": opts,
            "correct_index": 1,
            "difficulty": "medium",
        }

    def ap_controller(_rng: random.Random) -> Dict:
        opts = ["Access layer switch", "Network controller", "End hosts", "Patch panel"]
        return {
            "question": "In a controller-based network architecture, which component typically provides a centralized point for policy and network automation?",
            "options": opts,
            "correct_index": 1,
            "difficulty": "easy",
        }

    def ap_http_method_update(rng: random.Random) -> Dict:
        opts = _shuffle(rng, ["GET", "POST", "PUT", "DELETE"])
        return {
            "question": "In a REST API, which HTTP method is most commonly used to update an existing resource?",
            "options": opts,
            "correct_index": opts.index("PUT"),
            "difficulty": "easy",
        }

    def ap_http_status_created(rng: random.Random) -> Dict:
        opts = _shuffle(rng, ["200 OK", "201 Created", "404 Not Found", "500 Internal Server Error"])
        return {
            "question": "A client sends an HTTP POST to create a new resource. Which status code most commonly indicates successful creation?",
            "options": opts,
            "correct_index": opts.index("201 Created"),
            "difficulty": "medium",
        }

    def ap_data_format_json(rng: random.Random) -> Dict:
        opts = _shuffle(rng, ["JSON", "YAML", "CSV", "INI"])
        return {
            "question": "Which data format is most commonly used to exchange structured data with REST APIs?",
            "options": opts,
            "correct_index": opts.index("JSON"),
            "difficulty": "easy",
        }

    def ap_ansible_agentless(rng: random.Random) -> Dict:
        opts = _shuffle(rng, ["Ansible", "Puppet", "Chef", "SolarWinds"])
        return {
            "question": "Which automation tool is typically agentless and commonly uses SSH to connect to network devices?",
            "options": opts,
            "correct_index": opts.index("Ansible"),
            "difficulty": "medium",
        }

    def ap_netconf_port(_rng: random.Random) -> Dict:
        opts = _shuffle(_rng, ["830", "22", "443", "80"])
        return {
            "question": "By default, which TCP port does NETCONF use when running over SSH?",
            "options": opts,
            "correct_index": opts.index("830"),
            "difficulty": "easy",
        }

    def ap_restconf_port(_rng: random.Random) -> Dict:
        opts = _shuffle(_rng, ["443", "830", "22", "161"])
        return {
            "question": "RESTCONF commonly uses HTTPS. Which TCP port is used by default for HTTPS?",
            "options": opts,
            "correct_index": opts.index("443"),
            "difficulty": "easy",
        }

    def ap_http_content_type_header(rng: random.Random) -> Dict:
        host = _pick(rng, ["csr1000v.lab.local", "iosxe1.lab.local", "10.0.0.10"])
        path = _pick(rng, ["/restconf/data/ietf-interfaces:interfaces", "/restconf/data/native/interface", "/restconf/data/Cisco-IOS-XE-native:native"])
        correct = "Content-Type"
        opts = _shuffle(rng, [correct, "Accept", "Authorization", "User-Agent"])
        return {
            "question": (
                "A client sends an HTTP request:\n\n"
                f"POST {path} HTTP/1.1\n"
                f"Host: {host}\n"
                "Authorization: Bearer <token>\n"
                "Accept: application/yang-data+json\n"
                "Content-Type: application/yang-data+json\n\n"
                "{ ...JSON payload... }\n\n"
                "Which header tells the server the media type of the request BODY being sent?"
            ),
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "medium",
        }

    def ap_python_parse_json(rng: random.Random) -> Dict:
        var = _pick(rng, ["payload", "body", "resp_text"])
        correct = f"`json.loads({var})`"
        opts = _shuffle(
            rng,
            [
                correct,
                f"`json.dumps({var})`",
                f"`{var}.json()`",
                f"`yaml.load({var})`",
            ],
        )
        return {
            "question": (
                "A Python automation script receives a JSON string from an API response.\n\n"
                f"Which Python expression converts the JSON string in `{var}` into a Python object/dictionary?"
            ),
            "options": opts,
            "correct_index": opts.index(correct),
            "difficulty": "medium",
        }

    def ap_valid_json(rng: random.Random) -> Dict:
        iface = _rand_iface(rng)
        ip = _rand_doc_ip(rng)
        a = f'{{"interface":"{iface}","ip":"{ip}"}}'
        b = f"{{'interface':'{iface}','ip':'{ip}'}}"
        c = f'{{"interface":{iface},"ip":"{ip}"}}'
        d = f'{{"interface":"{iface}","ip":{ip}}}'
        opts = _shuffle(rng, [a, b, c, d])
        return {
            "question": "Which of the following is valid JSON?",
            "options": opts,
            "correct_index": opts.index(a),
            "difficulty": "hard",
        }

    def ap_yang_purpose(rng: random.Random) -> Dict:
        opts = _shuffle(
            rng,
            [
                "To model configuration and operational data used by APIs like NETCONF/RESTCONF",
                "To encrypt management traffic between devices",
                "To automatically discover neighbors on a LAN",
                "To translate private IPv4 addresses to public addresses",
            ],
        )
        return {
            "question": "What is the primary purpose of a YANG data model in network automation?",
            "options": opts,
            "correct_index": opts.index("To model configuration and operational data used by APIs like NETCONF/RESTCONF"),
            "difficulty": "medium",
        }

    t += [
        Template("Automation and Programmability", ap_rest),
        Template("Automation and Programmability", ap_netconf),
        Template("Automation and Programmability", ap_json_status),
        Template("Automation and Programmability", ap_controller),
        Template("Automation and Programmability", ap_http_method_update),
        Template("Automation and Programmability", ap_http_status_created),
        Template("Automation and Programmability", ap_data_format_json),
        Template("Automation and Programmability", ap_ansible_agentless),
        Template("Automation and Programmability", ap_netconf_port),
        Template("Automation and Programmability", ap_restconf_port),
        Template("Automation and Programmability", ap_http_content_type_header),
        Template("Automation and Programmability", ap_python_parse_json),
        Template("Automation and Programmability", ap_valid_json),
        Template("Automation and Programmability", ap_yang_purpose),
    ]

    return t


def generate_questions(
    *,
    count: int = 50,
    seed: Optional[object] = None,
    start_id: int = 1,
    domains: Optional[List[str]] = None,
    difficulties: Optional[List[str]] = None,
    order: str = "sorted",
) -> List[Dict]:
    if count < 1 or count > 2000:
        raise ValueError("count out of range")
    if start_id < 1:
        raise ValueError("start_id out of range")
    if order not in ("sorted", "random"):
        raise ValueError("order out of range")

    rng = random.Random(_seed_to_int(seed))
    templates = _templates()

    active_domains = DOMAINS if not domains else [d for d in domains if isinstance(d, str)]
    active_domains = [d for d in active_domains if d in DOMAINS]
    if not active_domains:
        raise ValueError("no valid domains")

    active_difficulties = DIFFICULTIES if not difficulties else [d for d in difficulties if isinstance(d, str)]
    active_difficulties = [d for d in active_difficulties if d in DIFFICULTIES]
    if not active_difficulties:
        raise ValueError("no valid difficulties")

    # Keep distribution balanced without making very large generations fail due to per-domain scarcity.
    min_per_domain = max(1, min(160, count // (len(active_domains) * 3)))
    hard_min = 0 if "hard" not in active_difficulties else max(6, int(count * 0.18))
    easy_min = 0 if "easy" not in active_difficulties else max(12, int(count * 0.30))
    if active_difficulties == ["easy"]:
        easy_min = count
    if active_difficulties == ["hard"]:
        hard_min = count

    by_domain: Dict[str, List[Template]] = {d: [] for d in DOMAINS}
    for temp in templates:
        if temp.category in by_domain:
            by_domain[temp.category].append(temp)

    per_domain = {d: 0 for d in DOMAINS}
    per_diff = {"easy": 0, "medium": 0, "hard": 0}
    seen = set()
    out: List[Dict] = []

    attempts = 0
    max_attempts = max(10000, count * 3000)
    while len(out) < count and attempts < max_attempts:
        attempts += 1

        remaining = count - len(out)
        hard_needed = hard_min - per_diff["hard"]
        easy_needed = easy_min - per_diff["easy"]

        under_domains = [d for d in active_domains if per_domain[d] < min_per_domain]
        target_domain = _pick(rng, under_domains) if under_domains else None

        must_hard = hard_needed > 0 and remaining <= hard_needed
        must_easy = (not must_hard) and easy_needed > 0 and remaining <= easy_needed
        prefer_hard = (not must_easy) and hard_needed > 0 and (must_hard or rng.random() < 0.6)
        prefer_easy = (not prefer_hard) and easy_needed > 0 and (must_easy or rng.random() < 0.35)

        candidates = by_domain.get(target_domain, []) if target_domain else [t for t in templates if t.category in active_domains]
        if not candidates:
            candidates = templates

        temp = _pick(rng, candidates)
        g = temp.fn(rng)

        if temp.category not in active_domains:
            continue
        if target_domain and temp.category != target_domain:
            continue
        if g["difficulty"] not in active_difficulties:
            continue
        if prefer_hard and g["difficulty"] != "hard":
            continue
        if prefer_easy and g["difficulty"] != "easy":
            continue

        options = list(g["options"])[:4]
        while len(options) < 4:
            options.append("")

        correct_index = int(g["correct_index"])
        if correct_index < 0 or correct_index > 3:
            continue

        signature = f'{temp.category}|{g["difficulty"]}|{g["question"]}|' + "|".join(options)
        if signature in seen:
            continue
        seen.add(signature)

        letters = ["A", "B", "C", "D"]
        q = {
            "id": 0,
            "question": g["question"],
            "options": {letters[i]: options[i] for i in range(4)},
            "correct_answer": letters[correct_index],
            "category": temp.category,
            "difficulty": g["difficulty"],
        }

        out.append(q)
        per_domain[temp.category] += 1
        per_diff[g["difficulty"]] += 1

    if len(out) < count:
        raise RuntimeError("could not generate enough unique questions")

    if order == "sorted":
        rank = {"easy": 0, "medium": 1, "hard": 2}
        out.sort(key=lambda q: (rank.get(q["difficulty"], 1), q["category"], q["question"]))
    else:
        rng.shuffle(out)
    for i, q in enumerate(out):
        q["id"] = start_id + i

    return out
