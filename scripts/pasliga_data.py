"""Pasliga verisi (app/data.json) için yardımcılar – yönetici konsoluyla aynı kurallar.

Kullanım (Python):
    from pasliga_data import *
    d = load('app/data.json')
    add_result(d, '15.12.2026', 'SONHO FC', 'AYIKSPOR', 3, 2, [['BATUHAN', 2], ['YENİ', 1]], [['SERKAN', 2]])
    save(d, 'app/data.json')
    export_excel(d, 'C:/.../Pasliga')   # 4 Excel dosyasını data.json'dan yeniden yazar
"""
import json, datetime, os
STAGES = ['YARI FİNAL', 'YARI FİNAL', 'ÇEYREK FİNAL', 'ÇEYREK FİNAL', '1.TUR', '1.TUR', '2.TUR', '2.TUR', '3.TUR', '3.TUR', '4.TUR', '4.TUR']
TZ = datetime.timezone(datetime.timedelta(hours=3))

def load(p): return json.load(open(p, encoding='utf-8'))
def save(d, p):
    d['updated'] = datetime.datetime.now(TZ).strftime('%d.%m.%Y %H:%M')
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

def in_lg(d, t, l): return any(s['t'] == t for s in d['leagues'][l]['standings'])
def leagues_of(d, t): return [l for l in d['leagues'] if in_lg(d, t, l)]
def match_league(d, h, a):
    both = [l for l in leagues_of(d, h) if l in leagues_of(d, a)]
    return both[0] if len(both) == 1 else 'genel' if len(both) == 2 else 'karma'
def team_league(d, t, ml):
    if ml != 'karma' and in_lg(d, t, ml): return ml
    ls = leagues_of(d, t); return ls[0] if ls else None

def resort(d, l):
    st = d['leagues'][l]['standings']
    st[:] = [s for _, s in sorted(enumerate(st), key=lambda x: (-x[1]['p'], -x[1]['av'], -x[1]['ag'], x[0]))]
    for i, s in enumerate(st):
        s['r'] = i + 1
        if l == 'genel':
            s['cup'] = 'ALTIN' if i < 12 else 'GÜMÜŞ' if i < 24 else 'BRONZ'
            s['stage'] = STAGES[i % 12] if i < 24 else ''
    sc = d['leagues'][l]['scorers']
    sc[:] = [x for _, x in sorted(enumerate(sc), key=lambda y: (-y[1]['g'], y[0]))]

def apply_match(d, m, sign):
    """sign=+1 maçı tabloya işler, -1 geri alır. m['tablo'] is False ise tabloya dokunmaz."""
    if m.get('tablo') is False: return
    touched = set()
    for t, gf, ga, goals in ((m['h'], m['hs'], m['as'], m.get('hg', [])), (m['a'], m['as'], m['hs'], m.get('ag', []))):
        l = team_league(d, t, m['l'])
        if not l: raise ValueError(f'Takım tabloda yok: {t}')
        touched.add(l)
        s = next(x for x in d['leagues'][l]['standings'] if x['t'] == t)
        s['o'] += sign; s['ag'] += sign * gf; s['yg'] += sign * ga
        if gf > ga: s['g'] += sign; s['p'] += 3 * sign
        elif gf == ga: s['b'] += sign; s['p'] += sign
        else: s['m'] += sign
        s['av'] = s['ag'] - s['yg']
        sc = d['leagues'][l]['scorers']
        for n, c in goals:
            x = next((y for y in sc if y['n'] == n and y['t'] == t), None)
            if not x:
                if sign < 0: continue
                x = {'n': n, 't': t, 'g': 0}; sc.append(x)
            x['g'] += sign * c
            if x['g'] <= 0: sc.remove(x)
    for l in touched: resort(d, l)

def find_fixture(d, dt, h, a):
    return next((f for f in d['fixtures'] if f['d'] == dt and {f['h'], f['a']} == {h, a}), None)

def add_result(d, dt, h, a, hs, as_, hg, ag, s=None, saha=None):
    """Yeni sonucu ekler, tabloya ve gol krallığına işler. Aynı gün aynı iki takımın fikstürü varsa ona bağlar."""
    if any(m['d'] == dt and {m['h'], m['a']} == {h, a} for m in d['matches']):
        raise ValueError(f'Bu maç zaten girilmiş: {dt} {h} – {a}')
    f = find_fixture(d, dt, h, a)
    m = {'id': max([x['id'] for x in d['matches']] + [0]) + 1, 'd': dt, 'l': match_league(d, h, a),
         'h': h, 'a': a, 'hs': hs, 'as': as_, 'hg': hg, 'ag': ag}
    if f: m['fx'] = f['id']; m.setdefault('s', f.get('s')); m.setdefault('saha', f.get('saha'))
    if s: m['s'] = s
    if saha: m['saha'] = saha
    d['matches'].append(m); apply_match(d, m, +1)
    return m

def export_excel(d, folder):
    """data.json'dan 4 Excel dosyasını yazar (mevcut dosyaların biçimi korunur)."""
    import openpyxl
    from copy import copy
    def fill(path, title, header, rows, sheet_title):
        if os.path.exists(path):
            wb = openpyxl.load_workbook(path); ws = wb.worksheets[0]
        else:
            wb = openpyxl.Workbook(); ws = wb.active; ws.title = sheet_title
        style = [copy(c._style) for c in ws[2]] if ws.max_row >= 2 else None
        if ws.max_row > 1: ws.delete_rows(2, ws.max_row)
        for i, v in enumerate(header, 1):
            if v is not None: ws.cell(1, i, v)
        if title: ws['B1'] = title
        for r, row in enumerate(rows, 2):
            for c, v in enumerate(row, 1):
                cell = ws.cell(r, c, v)
                if style and c - 1 < len(style): cell._style = copy(style[c - 1])
        return wb, ws
    hdr = [None, None, 'OYNADIĞI MAÇ', 'GALİBİYET', 'BERABERLİK', 'MAĞLUBİYET', 'ATTIĞI GOL', 'YEDİĞİ GOL', 'PUAN', 'AVERAJ']
    for l, fname in (('genel', 'genel_puan_durumu.xlsx'), ('gl', 'gençlik_ligi_puan_durumu.xlsx')):
        L = d['leagues'][l]
        rows = [[s['r'], s['t'], s['o'], s['g'], s['b'], s['m'], s['ag'], s['yg'], s['p'], s['av']] +
                ([(f"{s['cup']} - {s['stage']}" if s['stage'] else s['cup']) if s['cup'] else None] if l == 'genel' else []) for s in L['standings']]
        wb, ws = fill(os.path.join(folder, fname), L['title'], hdr + ([None] if l == 'genel' else []), rows, 'Puan Durumu')
        if l == 'genel':
            ws.column_dimensions['K'].width = 24
            for name in [n for n in wb.sheetnames if n != ws.title]: del wb[name]
            cup = wb.copy_worksheet(ws); cup.title = 'ALTIN KUPA'; cup['B1'] = 'PASLİGA ANTALYA ALTIN KUPA'
            if cup.max_row > 13: cup.delete_rows(14, cup.max_row)
            wb.active = 0
        wb.save(os.path.join(folder, fname))
    for l, fname in (('genel', 'genel_gol_krallığı.xlsx'), ('gl', 'gençlik_ligi_gol_krallığı.xlsx')):
        rows = [[x['n'], x['t'], x['g']] for x in d['leagues'][l]['scorers']]
        wb, ws = fill(os.path.join(folder, fname), None, ['GOL KRALLIĞI', 'TAKIM', 'GOL'], rows, 'Gol Krallığı')
        wb.save(os.path.join(folder, fname))
