"""뉴스·트렌드·영상 데이터를 사이트에 반영합니다.
사용법: python3 scripts/update.py --news news.json [--trend trend.json] [--videos videos.json]
news.json 은 기사 목록(배열)입니다. 저장소 최상위 폴더에서 실행하세요."""
import argparse, datetime as dt, json, re
KST = dt.timezone(dt.timedelta(hours=9))
now = dt.datetime.now(KST)
KEYS = ('cat', 'date', 'seen', 'brand', 'title', 'sum', 'outlet', 'url')
load = lambda p: json.load(open(p, encoding='utf-8'))
def save(p, d):
    with open(p, 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, indent=1)
a = argparse.ArgumentParser()
for k in ('news', 'trend', 'videos'): a.add_argument('--' + k)
a = a.parse_args()
feed = load('data/feed.json')
if a.news:
    have = {n['url'] for n in feed['news']} | {n['url'] for n in load('seed.json')['news']}
    added = 0
    for n in load(a.news):
        assert all(isinstance(n.get(k), str) and n[k].strip() for k in KEYS), f'빈 항목이 있음: {n}'
        assert n['cat'] in ('hair', 'living'), n['cat']
        assert re.match(r'https?://', n['url']), n['url']
        for k in ('date', 'seen'): dt.date.fromisoformat(n[k])
        assert n['date'] <= now.date().isoformat(), '미래 날짜: ' + n['date']
        if n['url'] in have: continue
        have.add(n['url']); feed['news'].append({k: n[k] for k in KEYS}); added += 1
    cut = (now.date() - dt.timedelta(days=90)).isoformat()
    feed['news'] = sorted((n for n in feed['news'] if n['date'] >= cut), key=lambda n: n['date'], reverse=True)
    feed['collectedAt'] = now.isoformat(timespec='seconds')
    print(f'새 기사 {added}건, 전체 {len(feed["news"])}건')
if a.videos:
    v = load(a.videos)
    assert v['asOf'] and v['items'] and all(i['title'] and i['url'] for i in v['items'])
    feed['videos'] = v; print(f'영상 {len(v["items"])}개')
save('data/feed.json', feed)
if a.trend:
    t = load(a.trend)
    assert len(t['naver']['weeks']) == 8 and t['naver']['text'].startswith('#') and t['google']['text']
    save('data/trend.json', t); print('검색 트렌드', t['naver']['asOf'], t['google']['asOf'])
