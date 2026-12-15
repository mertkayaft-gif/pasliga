"""YouTube yayın başlığındaki takımları Pasliga tablosundaki adlarla eşleştirir."""
import re, difflib
TR = str.maketrans('İIŞĞÜÖÇıişğüöç', 'IISGUOCIISGUOC')
SUF = {'FC', 'FK', 'SPOR', 'SK'}
ALIAS = {'KRISTAL GUCU': 'KRİSTAL OTEL FC', 'KAYHAN REKLAM REZERVE': 'KAYHAN REZERVE',
         'KAYHAN REZERV': 'KAYHAN REZERVE'}
def norm(s): return re.sub(r'\s+', ' ', re.sub(r'[^A-Z0-9]', ' ', s.upper().translate(TR))).strip()
def core(s):
    t = norm(s).split()
    while len(t) > 1 and t[-1] in SUF: t = t[:-1]
    return t
def sides(title):
    t = norm(title)
    t = re.sub(r'^PASLIGA\s*ANTALYA\s*', '', t)
    t = re.sub(r'^20\d\d\s*20\d\d\s*', '', t)
    p = re.split(r'\s+VS\s+', t)
    return p if len(p) == 2 else None
def score(a, team):
    ta, tt = core(a), core(team)
    ca, ct = ''.join(ta), ''.join(tt)
    if ''.join(norm(a).split()) == ''.join(norm(team).split()): return 250
    if ca == ct: return 200
    s = difflib.SequenceMatcher(None, ca, ct).ratio() * 100
    if ta and tt and ta[0] == tt[0] and len(ta[0]) >= 3: s += 30
    if len(ca) >= 4 and (ct.startswith(ca) or ca.startswith(ct)): s += 20
    return s
def team(a, teams):
    if norm(a) in ALIAS: return ALIAS[norm(a)]
    sc = sorted(((score(a, t), t) for t in teams), reverse=True)
    if not sc or sc[0][0] < 70: return None
    if len(sc) > 1 and sc[0][0] - sc[1][0] < 4 and sc[0][0] < 250: return None
    return sc[0][1]
def pair(title, teams):
    p = sides(title)
    if not p: return None
    h, a = team(p[0], teams), team(p[1], teams)
    return (h, a) if h and a and h != a else None
