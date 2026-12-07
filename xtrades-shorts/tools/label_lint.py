"""Check every on-screen label against the narration: flag label words the voice says within ±WIN seconds.
Numbers, dates, tickers and proper names are allowed (they are what the voice can't show)."""
import json, re, sys
WIN = 4.0
NAMES = set('''tesla spacex tsla avgo broadcom wolf wolfspeed spy sitm sitime vix s&p fomc cme fedwatch cboe bloomberg
global market intelligence interactive brokers sec dept war office strategic capital fed q3 q4 fiscal 8-k'''.split())
MONTHS = set('jan feb mar apr may jun jul aug sep oct nov dec mon tue wed thu fri sat sun am pm et'.split())
STOP = set('the a an of to in on at by and or for · vs'.split())
def norm(w): return re.sub(r"[^a-z&']", '', w.lower())
def stem(w): return re.sub(r"(ing|ed|es|s|e)$", "", w)
def lint(short):
    words = json.load(open(f'vo/vo_{short}.words.json'))
    ev = [e for e in json.load(open(f'build/events_{short}.json')) if e['type'] == 'text']
    out = []
    for e in ev:
        toks = [norm(t) for t in re.split(r'[\s·/]+', e['text'])]
        content = [t for t in toks if t and not t.isdigit() and t not in NAMES | MONTHS | STOP and re.search('[a-z]', t)]
        near = {stem(norm(w['w'])) for w in words if abs(w['s'] - e['t']) <= WIN}
        hits = [t for t in content if stem(t) in near]
        out.append((e['t'], e['kind'], e['text'], hits))
    return out
if __name__ == '__main__':
    bad = 0
    for s in sys.argv[1:]:
        print(f'== {s}')
        for t, k, txt, hits in lint(s):
            flag = ('  !! RESTATES: ' + ','.join(hits)) if hits and k != 'stamp' else ''
            if flag: bad += 1
            print(f'  {t:6.2f} {k:<6} {txt}{flag}')
    print('flags:', bad)
