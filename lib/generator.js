function fnv1a32(input) {
  let hash = 0x811c9dc5;
  for (let i = 0; i < input.length; i++) {
    hash ^= input.charCodeAt(i);
    hash = Math.imul(hash, 0x01000193);
  }
  return hash >>> 0;
}

function mulberry32(seedUInt32) {
  let t = seedUInt32 >>> 0;
  return function rand() {
    t += 0x6d2b79f5;
    let x = t;
    x = Math.imul(x ^ (x >>> 15), x | 1);
    x ^= x + Math.imul(x ^ (x >>> 7), x | 61);
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
}

function makeRng(seed) {
  if (seed === undefined) return mulberry32((Date.now() ^ (Math.random() * 0xffffffff)) >>> 0);
  if (typeof seed === "number" && Number.isFinite(seed)) return mulberry32(seed >>> 0);
  return mulberry32(fnv1a32(String(seed)));
}

function pick(rng, arr) {
  return arr[Math.floor(rng() * arr.length)];
}

function shuffleInPlace(rng, arr) {
  for (let i = arr.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [arr[i], arr[j]] = [arr[j], arr[i]];
  }
  return arr;
}

function toLetterOptions(optionsArray) {
  const letters = ["A", "B", "C", "D"];
  const options = {};
  for (let i = 0; i < 4; i++) options[letters[i]] = optionsArray[i];
  return options;
}

function makeQuestion({ id, question, optionsArray, correctIndex, category, difficulty }) {
  const letters = ["A", "B", "C", "D"];
  return {
    id,
    question,
    options: toLetterOptions(optionsArray),
    correct_answer: letters[correctIndex],
    category,
    difficulty
  };
}

function prefixToMask(prefix) {
  const bits = Math.max(0, Math.min(32, prefix));
  const mask = [];
  let remaining = bits;
  for (let i = 0; i < 4; i++) {
    const take = Math.max(0, Math.min(8, remaining));
    remaining -= take;
    mask.push(take === 0 ? 0 : 256 - Math.pow(2, 8 - take));
  }
  return mask.join(".");
}

function hostsForPrefix(prefix) {
  const hostBits = 32 - prefix;
  if (hostBits <= 1) return 0;
  return Math.pow(2, hostBits) - 2;
}

function makePlausibleNumberDistractors(rng, correct, candidates) {
  const set = new Set([correct]);
  const pool = Array.from(new Set(candidates.filter((n) => Number.isFinite(n) && n >= 0)));
  shuffleInPlace(rng, pool);
  for (const n of pool) {
    if (set.size >= 4) break;
    set.add(n);
  }
  while (set.size < 4) set.add(correct + Math.floor(rng() * 10) + 1);
  const arr = Array.from(set).slice(0, 4);
  shuffleInPlace(rng, arr);
  return arr;
}

function buildTemplates() {
  const templates = [];

  // Network Fundamentals
  templates.push((rng) => {
    const prefix = pick(rng, [24, 25, 26, 27, 28]);
    const usable = hostsForPrefix(prefix);
    const choices = makePlausibleNumberDistractors(rng, usable, [usable - 2, usable + 2, usable + 30, usable / 2, usable * 2, usable + 14]);
    const optionsArray = choices.map(String);
    const correctIndex = choices.indexOf(usable);
    return {
      question: `You are given an IPv4 subnet with prefix /${prefix}. How many usable host IP addresses are available?`,
      optionsArray,
      correctIndex,
      category: "Network Fundamentals",
      difficulty: prefix >= 27 ? "easy" : "medium"
    };
  });

  templates.push((rng) => {
    const variants = [
      { q: "intended for communication only on the local link", correct: "Link-local", wrong: ["Global unicast", "Unique local", "Anycast"] },
      { q: "routable on the public Internet", correct: "Global unicast", wrong: ["Link-local", "Unique local", "Multicast"] },
      { q: "not publicly routable and typically used internally (fc00::/7)", correct: "Unique local", wrong: ["Global unicast", "Link-local", "Anycast"] }
    ];
    const t = pick(rng, variants);
    const optionsArray = shuffleInPlace(rng, [t.correct, ...t.wrong]).slice(0, 4);
    const correctIndex = optionsArray.indexOf(t.correct);
    return {
      question: `Which IPv6 address type is ${t.q}?`,
      optionsArray,
      correctIndex,
      category: "Network Fundamentals",
      difficulty: "easy"
    };
  });

  templates.push((rng) => {
    const optionsArray = shuffleInPlace(rng, ["Source MAC", "Destination MAC", "EtherType", "FCS"]);
    const correctIndex = optionsArray.indexOf("Source MAC");
    return {
      question: "A switch builds its MAC address table by examining which Ethernet frame field on incoming frames?",
      optionsArray,
      correctIndex,
      category: "Network Fundamentals",
      difficulty: "easy"
    };
  });

  templates.push((rng) => {
    const optionsArray = shuffleInPlace(rng, ["Data plane", "Control plane", "Management plane", "Wireless plane"]);
    const correctIndex = optionsArray.indexOf("Data plane");
    return {
      question: "Which plane is primarily responsible for forwarding traffic based on the routing table and switching table?",
      optionsArray,
      correctIndex,
      category: "Network Fundamentals",
      difficulty: "easy"
    };
  });

  // Network Access
  templates.push((rng) => {
    const missing = pick(rng, [30, 40]);
    const allowed = missing === 30 ? "10,20" : "10,20,30";
    const optionsArray = [
      `switchport trunk native vlan ${missing}`,
      `switchport trunk allowed vlan add ${missing}`,
      "switchport mode access",
      "switchport nonegotiate"
    ].map((s) => `\`${s}\``);
    const correctIndex = 1;
    return {
      question:
        `A trunk link is up, but VLAN ${missing} traffic is not passing. Output:\n\n` +
        `SW1# show interfaces trunk\n` +
        `Port        Mode         Encapsulation  Status        Native vlan\n` +
        `Gi0/1       on           802.1q         trunking      1\n\n` +
        `Port        Vlans allowed on trunk\n` +
        `Gi0/1       ${allowed}\n\n` +
        `Which action fixes the issue on SW1?`,
      optionsArray,
      correctIndex,
      category: "Network Access",
      difficulty: "medium"
    };
  });

  templates.push((rng) => {
    const vlan = pick(rng, [10, 20, 30]);
    const optionsArray = ["`show ip interface brief`", "`show vlan brief`", "`show interfaces trunk`", `\`show spanning-tree vlan ${vlan}\``];
    const correctIndex = 1;
    return {
      question: "A PC cannot reach its default gateway on a switch access port. Which command most directly verifies the VLAN membership of the PC's access port?",
      optionsArray,
      correctIndex,
      category: "Network Access",
      difficulty: "easy"
    };
  });

  templates.push((rng) => {
    const vlan = pick(rng, [10, 20, 30]);
    const optionsArray = shuffleInPlace(rng, ["Root", "Designated", "Alternate", "Disabled"]);
    const correctIndex = optionsArray.indexOf("Root");
    return {
      question:
        `A switch shows:\n\n` +
        `SW1# show spanning-tree vlan ${vlan}\n` +
        `  Interface           Role Sts\n` +
        `  Gi0/1               Root FWD\n\n` +
        `What is the STP role of interface Gi0/1 for VLAN ${vlan}?`,
      optionsArray,
      correctIndex,
      category: "Network Access",
      difficulty: "medium"
    };
  });

  templates.push((rng) => {
    const optionsArray = ["PortFast only", "BPDU Guard only", "PortFast with BPDU Guard", "Root Guard with Loop Guard"];
    const correctIndex = 2;
    return {
      question: "You want access ports to transition to forwarding quickly but shut down if a switch is accidentally connected. Which feature combination best achieves this?",
      optionsArray,
      correctIndex,
      category: "Network Access",
      difficulty: "medium"
    };
  });

  templates.push((rng) => {
    const optionsArray = ["`show interfaces status`", "`show interfaces trunk`", "`show cdp neighbors detail`", "`show mac address-table dynamic`"];
    const correctIndex = 1;
    return {
      question: "Which command best verifies which VLANs are allowed on a trunk link?",
      optionsArray,
      correctIndex,
      category: "Network Access",
      difficulty: "easy"
    };
  });

  templates.push((rng) => {
    const optionsArray = shuffleInPlace(rng, [
      "Member interface settings must match (speed/duplex, trunking, allowed VLANs)",
      "Port-channel numbers must match on both switches",
      "EtherChannel requires identical interface descriptions",
      "EtherChannel only works with routed ports"
    ]);
    const correctIndex = optionsArray.indexOf("Member interface settings must match (speed/duplex, trunking, allowed VLANs)");
    return {
      question: "An EtherChannel between two switches does not bundle. Which condition most commonly prevents the channel from forming?",
      optionsArray,
      correctIndex,
      category: "Network Access",
      difficulty: "hard"
    };
  });

  // IP Connectivity
  templates.push((rng) => {
    const netA = pick(rng, ["10.10.20.0/24", "172.20.40.0/24", "192.168.60.0/24"]);
    const via = pick(rng, ["172.16.1.2", "10.0.0.2", "192.0.2.2"]);
    const optionsArray = ["EIGRP", "OSPF", "RIP", "Static routing"];
    const correctIndex = 1;
    return {
      question: `A router has the routing table entry:\n\nO ${netA} [110/65] via ${via}, 00:00:12, GigabitEthernet0/0\n\nWhich protocol installed this route?`,
      optionsArray,
      correctIndex,
      category: "IP Connectivity",
      difficulty: "easy"
    };
  });

  templates.push((rng) => {
    const dest = pick(rng, ["10.20.0.0", "172.16.0.0", "192.168.200.0"]);
    const prefix = pick(rng, [16, 20, 24]);
    const mask = prefixToMask(prefix);
    const nextHop = pick(rng, ["172.16.12.2", "192.0.2.2", "198.51.100.2"]);
    const wrongMask = prefixToMask(Math.min(30, prefix + 8));
    const wrongNextHop = pick(rng, ["172.16.12.0", "192.0.2.0", "198.51.100.0"]);
    const optionsArray = [
      `ip route ${dest} ${mask} ${nextHop}`,
      `ip route ${dest} ${wrongMask} ${nextHop}`,
      `ip route ${dest} ${mask} ${wrongNextHop}`,
      `ip route ${dest} ${mask} GigabitEthernet0/0`
    ].map((s) => `\`${s}\``);
    const correctIndex = 0;
    return {
      question: `You need a static route to reach ${dest}/${prefix} via next hop ${nextHop}. Which configuration is correct?`,
      optionsArray,
      correctIndex,
      category: "IP Connectivity",
      difficulty: "easy"
    };
  });

  templates.push((rng) => {
    const optionsArray = ["Advertise all routes to OSPF neighbors", "Provide a route for unknown destinations", "Prevent routing loops on the LAN", "Replace connected routes with lower AD"];
    const correctIndex = 1;
    return {
      question: "What is the primary purpose of a default route (0.0.0.0/0)?",
      optionsArray,
      correctIndex,
      category: "IP Connectivity",
      difficulty: "easy"
    };
  });

  templates.push((rng) => {
    const dest = pick(rng, ["10.10.10.9", "10.10.10.10"]);
    const optionsArray = ["192.0.2.2", "192.0.2.6", "192.0.2.10", "The packet is dropped due to overlapping routes"];
    const correctIndex = 2;
    return {
      question:
        `A router receives a packet destined to ${dest}. The routing table contains:\n\n` +
        `10.10.0.0/16 via 192.0.2.2\n` +
        `10.10.10.0/24 via 192.0.2.6\n` +
        `10.10.10.8/30 via 192.0.2.10\n\n` +
        `Which next hop is selected?`,
      optionsArray,
      correctIndex,
      category: "IP Connectivity",
      difficulty: "hard"
    };
  });

  templates.push((rng) => {
    const optionsArray = ["90", "100", "110", "120"];
    const correctIndex = 2;
    return {
      question: "What is the default administrative distance (AD) for OSPF routes on Cisco devices?",
      optionsArray,
      correctIndex,
      category: "IP Connectivity",
      difficulty: "easy"
    };
  });

  templates.push((rng) => {
    const ifName = pick(rng, ["GigabitEthernet0/0", "GigabitEthernet0/1"]);
    const ip = pick(rng, ["172.16.0.1/24", "10.0.12.1/30"]);
    const optionsArray = [
      "Different OSPF hello/dead timers",
      "Different OSPF process IDs",
      "Different interface bandwidth commands",
      "Different device hostnames"
    ];
    const correctIndex = 0;
    return {
      question:
        `Troubleshooting: R1 and R2 run OSPF on a shared Ethernet. Output on R1:\n\n` +
        `R1# show ip ospf interface ${ifName.toLowerCase()}\n` +
        `${ifName} is up, line protocol is up\n` +
        `  Internet Address ${ip}, Area 0\n` +
        `  Timer intervals configured, Hello 10, Dead 40\n\n` +
        `R1# show ip ospf neighbor\n\n<no output>\n\n` +
        `R2 is in area 0 and has the correct IP subnet. Which mismatch would still prevent adjacency?`,
      optionsArray,
      correctIndex,
      category: "IP Connectivity",
      difficulty: "hard"
    };
  });

  templates.push((rng) => {
    const optionsArray = ["`ipv6 unicast-routing`", "`ipv6 enable`", "`ip routing`", "`ipv6 dhcp server`"];
    const correctIndex = 0;
    return {
      question: "Which command enables IPv6 routing globally on a Cisco router?",
      optionsArray,
      correctIndex,
      category: "IP Connectivity",
      difficulty: "medium"
    };
  });

  // IP Services
  templates.push((rng) => {
    const optionsArray = ["DNS", "DHCP", "NTP", "SNMP"];
    const correctIndex = 1;
    return {
      question: "Which protocol is used to automatically assign IP addresses and other parameters (like DNS server) to hosts?",
      optionsArray,
      correctIndex,
      category: "IP Services",
      difficulty: "easy"
    };
  });

  templates.push((rng) => {
    const domain = pick(rng, ["www.example.com", "portal.company.test", "intranet.corp.local"]);
    const ip = pick(rng, ["8.8.8.8", "1.1.1.1", "9.9.9.9"]);
    const optionsArray = ["DHCP", "DNS", "NTP", "TFTP"];
    const correctIndex = 1;
    return {
      question: `A user can ping ${ip} but cannot open ${domain}. Which service is most likely misconfigured?`,
      optionsArray,
      correctIndex,
      category: "IP Services",
      difficulty: "easy"
    };
  });

  templates.push((rng) => {
    const optionsArray = ["Static NAT", "Dynamic NAT (pool)", "PAT (overload)", "Twice NAT"];
    const correctIndex = 2;
    return {
      question:
        `A router has:\n\n` +
        `interface GigabitEthernet0/0\n ip nat inside\n!\n` +
        `interface GigabitEthernet0/1\n ip nat outside\n!\n` +
        `ip nat inside source list 10 interface GigabitEthernet0/1 overload\n\n` +
        `What NAT type is being used?`,
      optionsArray,
      correctIndex,
      category: "IP Services",
      difficulty: "medium"
    };
  });

  templates.push((rng) => {
    const vlan = pick(rng, [10, 20, 30, 40]);
    const optionsArray = [
      "The router's WAN interface toward the DHCP server",
      "The router interface (or SVI) that receives the client DHCP broadcasts in that VLAN",
      "All router interfaces in the OSPF area",
      "The switch trunk port carrying the VLAN"
    ];
    const correctIndex = 1;
    return {
      question: `A router is acting as a DHCP relay for VLAN ${vlan}. Where should the ip helper-address command be applied?`,
      optionsArray,
      correctIndex,
      category: "IP Services",
      difficulty: "medium"
    };
  });

  templates.push((rng) => {
    const optionsArray = ["Best-effort forwarding", "Priority queuing for voice", "Random early detection for voice", "Traffic shaping on the LAN access port only"];
    const correctIndex = 1;
    return {
      question: "During peak hours, voice calls sound choppy. Which QoS mechanism is most appropriate to reduce delay and jitter for voice traffic?",
      optionsArray,
      correctIndex,
      category: "IP Services",
      difficulty: "hard"
    };
  });

  // Security Fundamentals
  templates.push((rng) => {
    const optionsArray = ["PortFast", "DHCP snooping", "DTP", "UDLD"];
    const correctIndex = 1;
    return {
      question: "A host on an access port is not getting an IP address from DHCP. Which switch feature, if misconfigured, would most likely prevent a DHCP OFFER from reaching the client?",
      optionsArray,
      correctIndex,
      category: "Security Fundamentals",
      difficulty: "medium"
    };
  });

  templates.push((rng) => {
    const optionsArray = ["`switchport port-security aging time`", "`switchport port-security maximum`", "`switchport port-security violation protect`", "`switchport port-security mac-address sticky`"];
    const correctIndex = 1;
    return {
      question: "Which port-security setting most directly limits the number of learned MAC addresses?",
      optionsArray,
      correctIndex,
      category: "Security Fundamentals",
      difficulty: "medium"
    };
  });

  templates.push((rng) => {
    const optionsArray = ["protect", "restrict", "shutdown", "monitor"];
    const correctIndex = 2;
    return {
      question:
        `A switch reports a port-security violation and the interface is down:\n\n` +
        `Gi0/10  err-disabled\n\n` +
        `Which port-security violation mode most commonly puts the port into err-disabled state?`,
      optionsArray,
      correctIndex,
      category: "Security Fundamentals",
      difficulty: "medium"
    };
  });

  templates.push((rng) => {
    const optionsArray = ["WEP", "WPA2-PSK", "WPA2-Enterprise (802.1X)", "Open authentication with captive portal"];
    const correctIndex = 2;
    return {
      question: "Which wireless security method provides the strongest protection for an enterprise WLAN within the CCNA scope?",
      optionsArray,
      correctIndex,
      category: "Security Fundamentals",
      difficulty: "medium"
    };
  });

  templates.push((rng) => {
    const dst = "203.0.113.10";
    const optionsArray = [
      "`access-list 101 permit tcp 10.5.5.0 0.0.0.255 host 203.0.113.10 eq 443`",
      "`access-list 101 permit udp 10.5.5.0 0.0.0.255 host 203.0.113.10 eq 443`",
      "`access-list 101 permit ip 10.5.5.0 0.0.0.255 host 203.0.113.10`",
      "`access-list 101 permit tcp host 203.0.113.10 10.5.5.0 0.0.0.255 eq 443`"
    ];
    const correctIndex = 0;
    return {
      question: `You need to permit only HTTPS from 10.5.5.0/24 to a server at ${dst}. Which ACL entry best matches the permit requirement?`,
      optionsArray,
      correctIndex,
      category: "Security Fundamentals",
      difficulty: "medium"
    };
  });

  templates.push((rng) => {
    const optionsArray = ["Telnet", "SSH", "HTTP", "TFTP"];
    const correctIndex = 1;
    return {
      question: "Which protocol provides secure, encrypted remote CLI access to network devices?",
      optionsArray,
      correctIndex,
      category: "Security Fundamentals",
      difficulty: "easy"
    };
  });

  templates.push((rng) => {
    const optionsArray = [
      "Standard ACLs can match TCP/UDP ports",
      "Standard ACLs can only filter based on destination IP",
      "Standard ACLs can only filter based on source IP",
      "Standard ACLs automatically permit established sessions"
    ];
    const correctIndex = 2;
    return {
      question: "Which statement about standard ACLs is true?",
      optionsArray,
      correctIndex,
      category: "Security Fundamentals",
      difficulty: "medium"
    };
  });

  templates.push((rng) => {
    const optionsArray = ["`ip domain-name` is missing", "`service password-encryption` is missing", "`banner motd` is missing", "`logging buffered` is missing"];
    const correctIndex = 0;
    return {
      question:
        `A router has:\n\n` +
        `line vty 0 4\n transport input ssh\n login local\n\n` +
        `IP connectivity is confirmed, but SSH login fails after you enter the username. Which missing configuration is the most likely cause (assuming no user accounts exist yet)?`,
      optionsArray,
      correctIndex,
      category: "Security Fundamentals",
      difficulty: "hard"
    };
  });

  // Automation and Programmability
  templates.push((rng) => {
    const optionsArray = ["REST", "SNMPv2c", "Telnet", "TFTP"];
    const correctIndex = 0;
    return {
      question: "Which API style commonly uses HTTP methods like GET, POST, PUT, and DELETE and often exchanges JSON payloads?",
      optionsArray,
      correctIndex,
      category: "Automation and Programmability",
      difficulty: "easy"
    };
  });

  templates.push((rng) => {
    const optionsArray = ["NETCONF", "FTP", "CDP", "LLDP"];
    const correctIndex = 0;
    return {
      question: "Which technology is used to securely manage and retrieve device configuration/state data using a data model (often YANG) over SSH?",
      optionsArray,
      correctIndex,
      category: "Automation and Programmability",
      difficulty: "medium"
    };
  });

  templates.push((rng) => {
    const iface = pick(rng, ["GigabitEthernet0/1", "GigabitEthernet0/2", "GigabitEthernet1/0"]);
    const optionsArray = [
      "The interface is shutdown",
      "The interface is enabled but has a physical/link problem",
      "The interface is in err-disabled state due to security",
      "The interface is up/up and passing traffic"
    ];
    const correctIndex = 1;
    return {
      question:
        `A network automation script receives JSON:\n\n` +
        `{\n  \"interface\": \"${iface}\",\n  \"admin_status\": \"up\",\n  \"oper_status\": \"down\"\n}\n\n` +
        `Which statement is the best interpretation?`,
      optionsArray,
      correctIndex,
      category: "Automation and Programmability",
      difficulty: "medium"
    };
  });

  templates.push((rng) => {
    const optionsArray = ["Access layer switch", "Network controller", "End hosts", "Patch panel"];
    const correctIndex = 1;
    return {
      question: "In a controller-based network architecture, which component typically provides a centralized point for policy and network automation?",
      optionsArray,
      correctIndex,
      category: "Automation and Programmability",
      difficulty: "easy"
    };
  });

  return templates;
}

function enforceFourOptions(optionsArray) {
  const out = optionsArray.slice(0, 4);
  while (out.length < 4) out.push("");
  return out;
}

function generateQuestions({ count = 50, seed, startId = 1 } = {}) {
  const rng = makeRng(seed);
  const templates = buildTemplates();
  if (templates.length < 12) throw new Error("insufficient templates");

  const domains = [
    "Network Fundamentals",
    "Network Access",
    "IP Connectivity",
    "IP Services",
    "Security Fundamentals",
    "Automation and Programmability"
  ];

  const minPerDomain =
    count >= 50 ? 6 :
    count >= 40 ? 5 :
    count >= 30 ? 4 :
    count >= 18 ? 2 : 1;

  const hardMin = Math.max(3, Math.floor(count * 0.16));
  const easyMin = Math.max(6, Math.floor(count * 0.28));

  const templatesByCategory = new Map();
  for (const d of domains) templatesByCategory.set(d, []);

  const metaRng = makeRng("template-meta");
  for (const t of templates) {
    let cat = undefined;
    try {
      cat = t(metaRng)?.category;
    } catch (_err) {
      cat = undefined;
    }
    if (templatesByCategory.has(cat)) templatesByCategory.get(cat).push(t);
  }

  const results = [];
  const seen = new Set();
  const perDomainCount = new Map(domains.map((d) => [d, 0]));
  const perDifficultyCount = new Map([["easy", 0], ["medium", 0], ["hard", 0]]);
  let attempts = 0;

  while (results.length < count && attempts < count * 120) {
    attempts++;

    const remaining = count - results.length;
    const hardNeeded = hardMin - (perDifficultyCount.get("hard") || 0);
    const easyNeeded = easyMin - (perDifficultyCount.get("easy") || 0);

    const underDomain = domains.filter((d) => (perDomainCount.get(d) || 0) < minPerDomain);
    const targetDomain = underDomain.length > 0 ? pick(rng, underDomain) : undefined;

    const mustHard = hardNeeded > 0 && remaining <= hardNeeded;
    const mustEasy = !mustHard && easyNeeded > 0 && remaining <= easyNeeded;
    const preferHard = !mustEasy && hardNeeded > 0 && (mustHard || rng() < 0.6);
    const preferEasy = !preferHard && easyNeeded > 0 && (mustEasy || rng() < 0.35);

    const candidateTemplates =
      targetDomain && (templatesByCategory.get(targetDomain) || []).length > 0
        ? templatesByCategory.get(targetDomain)
        : templates;

    const template = pick(rng, candidateTemplates);
    const generated = template(rng);

    const signature = `${generated.category}|${generated.difficulty}|${generated.question}|${generated.optionsArray.join("|")}`;
    if (seen.has(signature)) continue;

    if (targetDomain && generated.category !== targetDomain) continue;
    if (preferHard && generated.difficulty !== "hard") continue;
    if (preferEasy && generated.difficulty !== "easy") continue;

    seen.add(signature);

    const optionsArray = enforceFourOptions(generated.optionsArray);
    if (!(generated.correctIndex >= 0 && generated.correctIndex < 4)) continue;

    const q = makeQuestion({
      id: startId + results.length,
      question: generated.question,
      optionsArray,
      correctIndex: generated.correctIndex,
      category: generated.category,
      difficulty: generated.difficulty
    });

    results.push(q);

    perDomainCount.set(generated.category, (perDomainCount.get(generated.category) || 0) + 1);
    perDifficultyCount.set(generated.difficulty, (perDifficultyCount.get(generated.difficulty) || 0) + 1);
  }

  if (results.length < count) throw new Error("could not generate enough unique questions");
  return results;
}

module.exports = { generateQuestions };
