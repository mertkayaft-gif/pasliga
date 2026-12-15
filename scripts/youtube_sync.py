"""Pasliga YouTube kanalındaki yayınları okur, maçlara bağlar.
GitHub Actions'ta saatte bir çalışır: app/maclar.json'a "yt" ekler, app/data.json'a "videos" listesi yazar."""
import json, re, sys, os, datetime, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
from yt_match import pair

URL = 'https://www.youtube.com/@PasligAntalya/streams?hl=en&gl=TR'
TZ = datetime.timezone(datetime.timedelta(hours=3))

def fetch():
    req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/130 Safari/537.36',
                                               'Accept-Language': 'en-US,en;q=0.9', 'Cookie': 'CONSENT=YES+1'})
    html = urllib.request.urlopen(req, timeout=30).read().decode('utf-8')
    m = re.search(r'var ytInitialData = (\{.*?\});</script>', html, re.S)
    return json.loads(m.group(1))

def lockups(d):
    out = []
    def walk(o):
        if isinstance(o, dict):
            lv = o.get('lockupViewModel')
            if isinstance(lv, dict) and lv.get('contentId'):
                out.append(lv)
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(d); return out

def strings(o, key):
    r = []
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == key and isinstance(v, str): r.append(v)
                walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(o); return r

UNIT = {'second': 1/86400, 'minute': 1/1440, 'hour': 1/24, 'day': 1, 'week': 7, 'month': 30, 'year': 365}
UNIT_TR = {'sn': 1/86400, 'saniye': 1/86400, 'dk': 1/1440, 'dakika': 1/1440, 'sa': 1/24, 'saat': 1/24,
           'gün': 1, 'hafta': 7, 'ay': 30, 'yıl': 365}
def video(lv, now):
    title = lv.get('metadata', {}).get('lockupMetadataViewModel', {}).get('title', {}).get('content', '')
    texts = strings(lv.get('metadata', {}), 'content')
    styles = ' '.join(strings(lv.get('contentImage', {}), 'badgeStyle'))
    blob = ' '.join(texts)
    live = 'LIVE' in styles or 'watching' in blob or 'izliyor' in blob
    up = 'UPCOMING' in styles or 'Scheduled' in blob or 'Planlan' in blob or 'yayınlanacak' in blob
    d = None
    m = re.search(r'(\d+)\s*(mo|y|w|d|h|m|s)\s+ago', blob)
    if m: d = now - datetime.timedelta(days=int(m.group(1)) * {'s': 1/86400, 'm': 1/1440, 'h': 1/24, 'd': 1, 'w': 7, 'mo': 30, 'y': 365}[m.group(2)])
    m = re.search(r'(\d+)\s+(second|minute|hour|day|week|month|year)s?\s+ago', blob)
    if m: d = now - datetime.timedelta(days=int(m.group(1)) * UNIT[m.group(2)])
    m = re.search(r'(\d+)\s+(sn|saniye|dk|dakika|sa|saat|gün|hafta|ay|yıl)\.?\s+önce', blob)
    if m: d = now - datetime.timedelta(days=int(m.group(1)) * UNIT_TR[m.group(2)])
    return {'id': lv['contentId'], 'title': title, 'live': live, 'up': up, 'd': d.strftime('%d.%m.%Y') if d else None}

def dkey(s): g, a, y = map(int, s.split('.')); return datetime.date(y, a, g)

def main(app='app'):
    data = json.load(open(f'{app}/data.json', encoding='utf-8'))
    teams = sorted({s['t'] for l in data['leagues'].values() for s in l['standings']})
    now = datetime.datetime.now(TZ)
    seen = {v['id']: v['d'] for v in data.get('videos', [])}   # ilk görüldüğü tarih korunur
    vids = []
    for i, lv in enumerate(lockups(fetch())):
        v = video(lv, now)
        if i < 2: print('örnek:', v['title'][:60], '|', ' / '.join(strings(lv.get('metadata', {}), 'content'))[:160])
        if not v['d']: v['d'] = seen.get(v['id']) or now.strftime('%d.%m.%Y')
        p = pair(v['title'], teams)
        if p: v['h'], v['a'] = p
        vids.append(v)
    mp = f'{app}/maclar.json'
    matches = json.load(open(mp, encoding='utf-8')) if os.path.exists(mp) else []
    used = {m['yt'] for m in matches if m.get('yt')}
    for m in matches:
        if m.get('yt'): continue
        for v in vids:
            if v['id'] in used or v['live'] or v['up'] or 'h' not in v: continue
            if {v['h'], v['a']} == {m['h'], m['a']} and abs((dkey(v['d']) - dkey(m['d'])).days) <= 1:
                m['yt'] = v['id']; used.add(v['id']); break
    old = json.dumps([data.get('videos'), data.get('matches')], sort_keys=True)
    data['videos'] = [v for v in vids if 'h' in v]
    data['matches'] = matches
    if json.dumps([data['videos'], data['matches']], sort_keys=True) == old:
        print('değişiklik yok'); return
    json.dump(matches, open(mp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(data, open(f'{app}/data.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('güncellendi:', len(data['videos']), 'video,', sum(1 for m in matches if m.get('yt')), 'maçta kayıt')

if __name__ == '__main__':
    main(*sys.argv[1:])
