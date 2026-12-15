"""Pasliga Excel dosyalarından uygulamanın data.json'unu üretir.
Kullanım: python3 build_data.py <excel_klasörü> <çıktı data.json> [matches.json]"""
import openpyxl, re, json, sys, datetime, os
src, out = sys.argv[1], sys.argv[2]
matches_p = sys.argv[3] if len(sys.argv) > 3 else None
fixtures_p = sys.argv[4] if len(sys.argv) > 4 else None

# Gol dosyasındaki takım yazımı -> puan tablosundaki ad
ALIAS = {
 'genel': {'AVCU EMPİRE':'AVCUOĞLU EMPİRE','BLOOD SUCERS':'BLOOD SUCCERS','HAZAROĞLU RESTORANT':'HAZAROĞLU RESTAURANT',
  'KAYHAN REKLAM REZERVE':'KAYHAN REZERVE','KEPEZSPOR U20':'KEPEZSPOR','KRİSTAL GÜCÜ':'KRİSTAL OTEL FC','KÜMEVLER':'KÜME EVLER',
  'MESE UNİTED':'MESE FK','OTA BOCA JUNİORS':'OTA BOCA JR','WEST':'WEST EMPİRE','WEST EMPİRE REZERVE':'WEST EMPİRE REZERV'},
 'gl': {'KRİSTAL GÜCÜ':'KRİSTAL OTEL FC','YÜCE ATTALİA':'YÜCE ATTALLİA'},
}
TR = str.maketrans('İŞĞÜÖÇı','ISGUOCI')
def key(s, strip=False):
    s = re.sub(r'[^A-Z0-9]', '', s.upper().translate(TR))
    if strip:
        for suf in ('FC','FK','SPOR','DC'):
            if s.endswith(suf) and len(s) > len(suf)+2: return s[:-len(suf)]
    return s
def num(v): return int(str(v).replace(' ','')) if v not in (None,'') else 0
def sheet(f): return openpyxl.load_workbook(os.path.join(src, f)).worksheets[0]

LEAGUES = {'genel': ('Ana Lig','genel_puan_durumu.xlsx','genel_gol_krallığı.xlsx'),
           'gl': ('Gençlik Ligi','gençlik_ligi_puan_durumu.xlsx','gençlik_ligi_gol_krallığı.xlsx')}
data = {'updated': datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3))).strftime('%d.%m.%Y %H:%M'),
        'leagues': {}, 'matches': [], 'fixtures': []}
unmatched = []
for lid, (label, pf, gf) in LEAGUES.items():
    ws = sheet(pf)
    st = []
    for r in ws.iter_rows(min_row=2, max_col=11, values_only=True):
        if not r[1]: continue
        r = tuple(r) + (None,)*(11-len(r))
        d = (r[10] or '').strip() if isinstance(r[10], str) else ''
        cup, stage = '', d
        if d.startswith(('ALTIN','GÜMÜŞ')):
            cup, stage = d.split('-',1)[0].strip(), d.split('-',1)[1].strip()
        st.append({'r':num(r[0]),'t':str(r[1]).strip(),'o':num(r[2]),'g':num(r[3]),'b':num(r[4]),'m':num(r[5]),
                   'ag':num(r[6]),'yg':num(r[7]),'p':num(r[8]),'av':num(r[9]),'cup':cup,'stage':stage})
    exact = {key(s['t']): s['t'] for s in st}
    loose = {}
    for s in st: loose.setdefault(key(s['t'], True), []).append(s['t'])
    sc = []
    for r in sheet(gf).iter_rows(min_row=2, max_col=3, values_only=True):
        if not r[0] or not r[1]: continue
        raw = str(r[1]).strip()
        t = ALIAS[lid].get(raw) or exact.get(key(raw))
        if not t:
            c = loose.get(key(raw, True), [])
            t = c[0] if len(c) == 1 else None
        if not t: unmatched.append((lid, raw)); t = raw
        sc.append({'n':str(r[0]).strip(),'t':t,'g':num(r[2])})
    sc.sort(key=lambda x: -x['g'])
    data['leagues'][lid] = {'name': label, 'title': str(ws['B1'].value).strip(), 'standings': st, 'scorers': sc}
if matches_p and os.path.exists(matches_p):
    data['matches'] = json.load(open(matches_p, encoding='utf-8'))
if fixtures_p and os.path.exists(fixtures_p):
    data['fixtures'] = json.load(open(fixtures_p, encoding='utf-8'))
if os.path.exists(out):
    try: data['videos'] = json.load(open(out, encoding='utf-8')).get('videos', [])
    except Exception: pass
json.dump(data, open(out,'w',encoding='utf-8'), ensure_ascii=False, separators=(',',':'))
print('ok', {k:(len(v['standings']),len(v['scorers'])) for k,v in data['leagues'].items()}, 'maç:', len(data['matches']))
if unmatched: print('EŞLEŞMEYEN TAKIMLAR:', unmatched)
