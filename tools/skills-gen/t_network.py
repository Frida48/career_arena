"""Şəbəkələr: IP ünvanlama və alt şəbəkə hesablamaları Python ipaddress modulu ilə dəqiq hesablanır; qalanları bilik sualları."""
import ipaddress as ip

from skcore import Bad, mcqs

PORTS = [("HTTP", 80), ("HTTPS", 443), ("SSH", 22), ("FTP (idarəetmə)", 21), ("DNS", 53), ("SMTP", 25), ("Telnet", 23), ("RDP", 3389), ("MySQL", 3306),
         ("PostgreSQL", 5432), ("POP3", 110), ("IMAP", 143)]


def mcq(t, a, d, why="", code=None):
    d = [x for x in dict.fromkeys(map(str, d)) if x != str(a)]
    if len(d) < 4:
        raise Bad
    return dict(kind="mcq", t=t, a=str(a), d=d[:4], why=why, code=code)


def op(t, ans, why="", code=None):
    return dict(kind="open", t=t, ans=str(ans), why=why, code=code)


def Q(t, a, d, why, closed):
    return mcq(t, a, d, why) if closed else op(t, a, why)


def rand_ip(r, private=True):
    k = r.randint(0, 2)
    if k == 0:
        return ip.IPv4Address(f"192.168.{r.randint(0, 255)}.{r.randint(1, 254)}")
    if k == 1:
        return ip.IPv4Address(f"10.{r.randint(0, 255)}.{r.randint(0, 255)}.{r.randint(1, 254)}")
    return ip.IPv4Address(f"172.{r.randint(16, 31)}.{r.randint(0, 255)}.{r.randint(1, 254)}")


def mask_of(p):
    return str(ip.IPv4Network(f"0.0.0.0/{p}").netmask)


# ======================= BAŞLANĞIC =======================
def b_mask(r, closed=True):
    p = r.choice([8, 16, 24, 25, 26, 27, 28, 30])
    t = f"/{p} prefiksinə uyğun alt şəbəkə maskası hansıdır?"
    return Q(t, mask_of(p), [mask_of(x) for x in [8, 16, 24, 25, 26, 27, 28, 29, 30] if x != p], "Prefiks maskada soldan neçə bitin 1 olduğunu göstərir.", closed)


def b_prefix(r, closed=True):
    p = r.choice([8, 16, 24, 25, 26, 27, 28, 29])
    t = f"{mask_of(p)} maskası hansı prefiksə (CIDR) uyğundur? (yalnız ədədi yazın)"
    return Q(t, p, [x for x in [p - 1, p + 1, p - 8, p + 8, 32 - p] if 0 < x <= 32], "Maskadakı 1 bitlərinin sayı prefiksdir.", closed)


def b_hosts(r, closed=True):
    p = r.choice([24, 25, 26, 27, 28, 29, 30])
    n = 2 ** (32 - p) - 2
    t = f"/{p} alt şəbəkəsində neçə istifadə oluna bilən host ünvanı var?"
    return Q(t, n, [n + 2, n + 1, 2 ** (32 - p) * 2, n // 2], "2^(32 − prefiks) − 2: şəbəkə və yayım (broadcast) ünvanları istifadə olunmur.", closed)


def b_class_private(r, closed=True):
    cands = ["192.168.1.10", "10.5.4.3", "172.16.0.9", "172.31.200.1", "8.8.8.8", "172.32.0.1", "11.0.0.1", "192.169.1.1", "1.1.1.1", "100.64.0.1"]
    priv = [c for c in cands if ip.IPv4Address(c) in ip.IPv4Network("10.0.0.0/8") or ip.IPv4Address(c) in ip.IPv4Network("172.16.0.0/12") or ip.IPv4Address(c) in ip.IPv4Network("192.168.0.0/16")]
    pub = [c for c in cands if c not in priv and c != "100.64.0.1"]
    if not closed:
        raise Bad
    ans = r.choice(priv)
    return mcq("Hansı IP ünvanı özəl (private, RFC 1918) ünvandır?", ans, r.sample(pub, 4), "Özəl diapazonlar: 10.0.0.0/8, 172.16.0.0/12 (172.16–172.31), 192.168.0.0/16.")


def b_port(r, closed=True):
    name, port = r.choice(PORTS)
    t = f"{name} protokolu standart olaraq hansı portdan istifadə edir?"
    return Q(t, port, [p for n, p in PORTS if p != port], "", closed)


def b_binary(r, closed=True):
    n = r.randint(1, 255)
    k = r.randint(0, 1)
    if k == 0:
        t = f"{n} onluq ədədinin 8 bitlik ikilik yazılışı hansıdır?"
        a = f"{n:08b}"
        wrong = [f"{(n + d) % 256:08b}" for d in (1, 2, 4, 8, 16, 128)] + [a[::-1]]
    else:
        b = f"{n:08b}"
        t = f"{b} ikilik ədədi onluq say sistemində neçədir?"
        a = n
        wrong = [n + 1, n - 1, int(b[::-1], 2), n ^ 1, n + 2]
    return Q(t, a, wrong, "Bitlərin çəkiləri: 128, 64, 32, 16, 8, 4, 2, 1.", closed)


# ======================= ORTA =======================
def _net(r, pmin=20, pmax=30):
    p = r.randint(pmin, pmax)
    a = rand_ip(r)
    return a, ip.IPv4Interface(f"{a}/{p}").network, p


def m_network_addr(r, closed=True):
    a, net, p = _net(r)
    t = f"{a}/{p} ünvanının aid olduğu şəbəkə ünvanı hansıdır?"
    wrong = [str(net.network_address + 1), str(net.broadcast_address), str(ip.IPv4Interface(f"{a}/{min(32, p + 1)}").network.network_address),
             str(ip.IPv4Interface(f"{a}/{max(8, p - 1)}").network.network_address), str(a)]
    return Q(t, net.network_address, wrong, "Şəbəkə ünvanı = IP ünvanı AND maska.", closed)


def m_broadcast(r, closed=True):
    a, net, p = _net(r)
    t = f"{a}/{p} şəbəkəsinin yayım (broadcast) ünvanı hansıdır?"
    wrong = [str(net.broadcast_address - 1), str(net.network_address), str(ip.IPv4Interface(f"{a}/{min(32, p + 1)}").network.broadcast_address),
             str(ip.IPv4Interface(f"{a}/{max(8, p - 1)}").network.broadcast_address), str(net.broadcast_address + 1)]
    return Q(t, net.broadcast_address, wrong, "Yayım ünvanında host hissəsinin bütün bitləri 1-dir.", closed)


def m_range(r, closed=True):
    a, net, p = _net(r, 22, 29)
    first, last = net.network_address + 1, net.broadcast_address - 1
    k = r.randint(0, 1)
    t = f"{a}/{p} şəbəkəsində {'ilk' if k == 0 else 'son'} istifadə oluna bilən host ünvanı hansıdır?"
    ans = first if k == 0 else last
    wrong = [str(net.network_address), str(net.broadcast_address), str(first + 1), str(last - 1), str(last if k == 0 else first)]
    return Q(t, ans, wrong, "İlk host = şəbəkə ünvanı + 1, son host = yayım ünvanı − 1.", closed)


def m_same_net(r, closed=True):
    a, net, p = _net(r, 22, 28)
    if r.random() < 0.5:
        b = ip.IPv4Address(int(net.network_address) + r.randint(1, net.num_addresses - 2))
    else:
        b = ip.IPv4Address(int(net.broadcast_address) + r.randint(1, 200))
    same = b in net
    if not closed:
        raise Bad
    t = f"{a}/{p} və {b}/{p} ünvanları eyni alt şəbəkədədirmi?"
    return mcq(t, "bəli" if same else "xeyr", ["xeyr" if same else "bəli", "yalnız maska /24 olsaydı", "müəyyən etmək olmaz", "yalnız şlüz eyni olarsa"],
               f"Hər ikisinin şəbəkə ünvanı hesablanır: {net.network_address} və {ip.IPv4Interface(f'{b}/{p}').network.network_address}.")


def m_subnets(r, closed=True):
    base = r.choice([16, 20, 22, 24])
    need = r.randint(3, 30)
    bits = (need - 1).bit_length()
    newp = base + bits
    if newp > 30:
        raise Bad
    t = f"/{base} şəbəkəsini ən azı {need} bərabər alt şəbəkəyə bölmək üçün yeni prefiks ən azı neçə olmalıdır?"
    return Q(t, newp, [newp - 1, newp + 1, base + need, base + bits * 2], f"2^{bits} ≥ {need}: {bits} bit əlavə olunur.", closed)


def m_hosts_need(r, closed=True):
    need = r.randint(5, 500)
    bits = (need + 2 - 1).bit_length()
    p = 32 - bits
    t = f"Alt şəbəkədə ən azı {need} host olmalıdır. Ən böyük (ən dar) uyğun prefiks hansıdır? (yalnız ədədi yazın)"
    return Q(t, p, [p + 1, p - 1, 32 - (need).bit_length() if 32 - need.bit_length() != p else p + 2, p - 2], f"2^(32 − p) − 2 ≥ {need} şərtini ödəyən ən böyük p.", closed)


# ======================= İRƏLİ =======================
def a_vlsm(r, closed=True):
    base = ip.IPv4Network(f"192.168.{r.randint(0, 255)}.0/24")
    reqs = sorted(r.sample([100, 60, 50, 30, 25, 12, 10, 5, 2], 3), reverse=True)
    cur = base.network_address
    nets = []
    for h in reqs:
        p = 32 - (h + 1).bit_length()
        n = ip.IPv4Network(f"{cur}/{p}")
        nets.append(n)
        cur = n.broadcast_address + 1
    k = r.randrange(3)
    t = (f"{base} şəbəkəsi VLSM ilə bölünür. Alt şəbəkələr {', '.join(map(str, reqs))} host tələbinə görə böyükdən kiçiyə ardıcıl ayrılır "
         f"(hər biri mümkün olan ən kiçik ölçüdə, əvvəlkinin ardınca). {k + 1}-ci alt şəbəkə hansıdır?")
    ans = str(nets[k])
    wrong = [str(ip.IPv4Network(f"{nets[k].network_address}/{nets[k].prefixlen + 1}")), str(ip.IPv4Network(f"{nets[k].network_address}/{nets[k].prefixlen - 1}", strict=False)),
             str(nets[(k + 1) % 3]), str(ip.IPv4Network(f"{nets[k].broadcast_address + 1}/{nets[k].prefixlen}", strict=False))]
    return Q(t, ans, wrong, "Hər tələb üçün 2^(32 − p) − 2 ≥ host şərtini ödəyən ən kiçik blok seçilir və növbəti blok əvvəlkinin yayım ünvanından sonra başlayır.", closed)


def a_summarize(r, closed=True):
    p = r.choice([22, 23, 24])
    n = r.choice([2, 4])
    base = ip.IPv4Network(f"10.{r.randint(0, 255)}.{r.randrange(0, 256, 8)}.0/{p}", strict=False)
    sup = base.supernet(prefixlen_diff=n.bit_length() - 1)
    subs = list(sup.subnets(new_prefix=p))[:n]
    t = f"{', '.join(map(str, subs))} şəbəkələrini əhatə edən ən kiçik ümumiləşdirilmiş (summary) marşrut hansıdır?"
    wrong = [str(sup.supernet()), str(subs[0]), str(ip.IPv4Network(f"{sup.network_address}/{sup.prefixlen + 1}")), str(ip.IPv4Network(f"{sup.network_address}/{max(8, sup.prefixlen - 2)}", strict=False))]
    return Q(t, sup, wrong, "Ümumiləşdirmə: bütün şəbəkələrin ortaq ən uzun bit prefiksi tapılır.", closed)


def a_ipv6(r, closed=True):
    groups = [r.choice([0, 0, 0, r.randint(1, 0xffff)]) for _ in range(8)]
    full = ":".join(f"{g:04x}" for g in groups)
    comp = ip.IPv6Address(full).compressed
    if comp == full:
        raise Bad
    t = f"{full} IPv6 ünvanının qısaldılmış (compressed) yazılışı hansıdır?"
    alt = [comp.replace("::", ":0:", 1) if "::" in comp else comp + "::", full.replace(":0000", ":0"), comp.upper(), comp.replace("::", ":::", 1)]
    if not closed:
        raise Bad
    return mcq(t, comp, alt + [":".join(f"{g:x}" for g in groups)], "Hər qrupdakı aparıcı sıfırlar atılır; ardıcıl sıfır qruplarının ən uzunu bir dəfə «::» ilə əvəz olunur.")


def a_wildcard(r, closed=True):
    p = r.choice([16, 20, 22, 24, 26, 27, 28, 30])
    wc = str(ip.IPv4Network(f"0.0.0.0/{p}").hostmask)
    t = f"/{p} maskasına uyğun wildcard (ACL) maskası hansıdır?"
    return Q(t, wc, [mask_of(p), str(ip.IPv4Network(f"0.0.0.0/{min(32, p + 1)}").hostmask), str(ip.IPv4Network(f"0.0.0.0/{p - 1}").hostmask), "0.0.0.0"],
             "Wildcard maska = 255.255.255.255 − alt şəbəkə maskası.", closed)


def a_transfer(r, closed=True):
    size = r.choice([100, 250, 500, 800, 1000])  # MB
    speed = r.choice([10, 20, 50, 100, 200])  # Mbit/s
    sec = size * 8 / speed
    if sec != int(sec):
        raise Bad
    t = f"{size} MB həcmli fayl {speed} Mbit/s sürətli kanalla neçə saniyəyə ötürülür? (1 bayt = 8 bit, əlavə xərclər nəzərə alınmır)"
    return Q(t, int(sec), [int(size / speed), int(sec * 2), int(size * 8 * speed / 1000) or 1, int(sec) + 8], "Bitə çevrilmə: MB × 8 = Mbit; zaman = həcm / sürət.", closed)


def a_hosts_total(r, closed=True):
    p = r.choice([16, 20, 22, 23])
    np_ = p + r.randint(2, 6)
    count = 2 ** (np_ - p)
    hosts = 2 ** (32 - np_) - 2
    if hosts < 2:
        raise Bad
    t = f"/{p} şəbəkəsi /{np_} alt şəbəkələrinə bölünür. Neçə alt şəbəkə alınır və hər birində neçə istifadə oluna bilən host olur? (cavab: «alt şəbəkə sayı, host sayı»)"
    if not closed:
        raise Bad
    a = f"{count}, {hosts}"
    return mcq(t, a, [f"{count}, {hosts + 2}", f"{count * 2}, {hosts // 2}", f"{np_ - p}, {hosts}", f"{count - 2}, {hosts}"], "Alt şəbəkə sayı 2^(yeni − köhnə prefiks), host sayı 2^(32 − yeni prefiks) − 2.")


def tpl(f, **kw):
    return lambda r: f(r, **kw)


K_BEGIN = mcqs([
    ("OSI modeli neçə səviyyədən ibarətdir?", "7", ["4", "5", "6", "8"]),
    ("IP ünvanları OSI modelinin hansı səviyyəsində işləyir?", "şəbəkə (3-cü) səviyyəsi", ["kanal (2-ci) səviyyəsi", "nəqliyyat (4-cü) səviyyəsi", "fiziki (1-ci) səviyyə", "tətbiq (7-ci) səviyyəsi"]),
    ("MAC ünvanı neçə bitdir?", "48", ["32", "64", "128", "16"]),
    ("IPv4 ünvanı neçə bitdir?", "32", ["48", "64", "128", "16"]),
    ("IPv6 ünvanı neçə bitdir?", "128", ["64", "32", "256", "48"]),
    ("Domen adını IP ünvanına çevirən xidmət hansıdır?", "DNS", ["DHCP", "NAT", "ARP", "FTP"]),
    ("Cihazlara avtomatik IP ünvanı verən protokol hansıdır?", "DHCP", ["DNS", "HTTP", "SMTP", "ICMP"]),
    ("ping əmri hansı protokoldan istifadə edir?", "ICMP", ["TCP", "UDP", "ARP", "HTTP"]),
    ("Yerli şəbəkədə cihazları birləşdirən və MAC ünvanlarına görə çərçivələri ötürən cihaz hansıdır?", "switch (kommutator)", ["router", "modem", "hub-dan başqa heç biri", "repeater"]),
    ("Fərqli şəbəkələr arasında paketləri yönləndirən cihaz hansıdır?", "router (marşrutlaşdırıcı)", ["switch", "hub", "access point həmişə", "şəbəkə kartı"]),
])
K_MID = mcqs([
    ("TCP ilə UDP arasındakı əsas fərq nədir?", "TCP etibarlı, əlaqə yönümlüdür; UDP əlaqəsiz və çatdırılmanı təmin etmir", ["fərq yoxdur", "UDP etibarlıdır, TCP deyil", "TCP yalnız video üçündür", "UDP yalnız e-poçt üçündür"]),
    ("TCP əlaqəsinin qurulması (three-way handshake) hansı ardıcıllıqla olur?", "SYN → SYN-ACK → ACK", ["ACK → SYN → FIN", "SYN → ACK → FIN", "HELLO → OK → START", "FIN → ACK → SYN"]),
    ("ARP protokolu nə edir?", "IP ünvanına uyğun MAC ünvanını tapır", ["domen adını IP-yə çevirir", "IP ünvanı paylayır", "faylları ötürür", "paketləri şifrələyir"]),
    ("NAT nə üçün istifadə olunur?", "özəl IP ünvanlarını ictimai ünvana çevirib internetə çıxış vermək üçün", ["domen adlarını həll etmək üçün", "MAC ünvanlarını dəyişmək üçün", "trafiki şifrələmək üçün", "e-poçt göndərmək üçün"]),
    ("Default gateway nədir?", "yerli şəbəkədən kənara gedən paketlərin göndərildiyi router ünvanı", ["DNS serverinin ünvanı", "kompüterin MAC ünvanı", "şəbəkənin yayım ünvanı", "DHCP serveri həmişə"]),
    ("VLAN nə imkan verir?", "fiziki bir switch üzərində məntiqi olaraq ayrı şəbəkələr yaratmağa", ["simsiz şəbəkə yaratmağa", "trafiki şifrələməyə", "IP ünvanlarını paylamağa", "internet sürətini artırmağa"]),
    ("127.0.0.1 ünvanı nədir?", "geri dönmə (loopback) — kompüterin özü", ["router ünvanı", "yayım ünvanı", "DNS serveri", "ictimai IP"]),
    ("HTTP 404 status kodu nə deməkdir?", "resurs tapılmadı", ["server xətası", "uğurlu sorğu", "icazə yoxdur", "yönləndirmə"]),
])
K_ADV = mcqs([
    ("OSPF hansı növ marşrutlaşdırma protokoludur?", "link-state (keçid vəziyyəti)", ["distance-vector", "path-vector", "statik", "hibrid EIGRP"]),
    ("BGP-nin əsas vəzifəsi nədir?", "avtonom sistemlər (məs. provayderlər) arasında marşrutlaşdırma", ["yerli şəbəkədə IP paylamaq", "domen adlarını həll etmək", "MAC ünvanlarını öyrənmək", "simsiz şəbəkəni idarə etmək"]),
    ("TLS əl sıxmasında (handshake) server nəyi təqdim edir ki, müştəri onun kimliyini yoxlasın?", "rəqəmsal sertifikat", ["parol", "MAC ünvanı", "IP ünvanı", "cookie"]),
    ("MTU nədir?", "bir çərçivədə ötürülə bilən maksimum məlumat ölçüsü", ["minimum ötürmə sürəti", "maksimum IP sayı", "marşrutlaşdırma cədvəli", "şifrələmə növü"]),
    ("QUIC (HTTP/3) hansı nəqliyyat protokolu üzərində qurulub?", "UDP", ["TCP", "SCTP", "ICMP", "ARP"]),
    ("Spanning Tree Protocol (STP) nəyin qarşısını alır?", "switch-lər arasında dövrlərin (loop) yaratdığı yayım fırtınasının", ["IP toqquşmalarının", "DNS hücumlarının", "zəif parolların", "paket şifrələnməsinin"]),
    ("DNS-də A və AAAA qeydləri arasındakı fərq nədir?", "A — IPv4, AAAA — IPv6 ünvanını göstərir", ["A — poçt serveri, AAAA — veb server", "fərq yoxdur", "A — ləqəb, AAAA — əsas ad", "A — mətn, AAAA — xidmət"]),
    ("CIDR-in əsas üstünlüyü nədir?", "sinifsiz ünvanlama ilə IP ünvanlarının daha səmərəli bölünməsi və marşrutların ümumiləşdirilməsi", ["daha sürətli ötürmə", "şifrələmə", "MAC ünvanlarının qısaldılması", "DNS-in sürətlənməsi"]),
])

BEGIN_C = [("mask", b_mask), ("pref", b_prefix), ("hosts", b_hosts), ("priv", b_class_private), ("port", b_port), ("bin", b_binary)] + K_BEGIN
BEGIN_O = [("mask", tpl(b_mask, closed=False)), ("pref", tpl(b_prefix, closed=False)), ("hosts", tpl(b_hosts, closed=False)),
           ("port", tpl(b_port, closed=False)), ("bin", tpl(b_binary, closed=False))]
MID_C = [("net", m_network_addr), ("bc", m_broadcast), ("rng", m_range), ("same", m_same_net), ("subn", m_subnets), ("need", m_hosts_need)] + K_MID
MID_O = [("net", tpl(m_network_addr, closed=False)), ("bc", tpl(m_broadcast, closed=False)), ("rng", tpl(m_range, closed=False)),
         ("subn", tpl(m_subnets, closed=False)), ("need", tpl(m_hosts_need, closed=False))]
ADV_C = [("vlsm", a_vlsm), ("sum", a_summarize), ("v6", a_ipv6), ("wc", a_wildcard), ("tr", a_transfer), ("ht", a_hosts_total), ("net", m_network_addr)] + K_ADV
ADV_O = [("vlsm", tpl(a_vlsm, closed=False)), ("sum", tpl(a_summarize, closed=False)), ("wc", tpl(a_wildcard, closed=False)), ("tr", tpl(a_transfer, closed=False)),
         ("bc", tpl(m_broadcast, closed=False)), ("rng", tpl(m_range, closed=False)), ("need", tpl(m_hosts_need, closed=False))]
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}
