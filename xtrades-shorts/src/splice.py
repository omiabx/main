"""Splice the corrected CTA (all videos) and SPY line (video 3) into the narrations at silent gaps."""
import json, subprocess, numpy as np
SR = 48000
def load(f):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,dtype=np.float32).copy()
def save(x, f):
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s24le',f],input=x.astype(np.float32).tobytes(),check=True)
def rms_db(x):
    return 20*np.log10(np.sqrt(np.mean(x[np.abs(x)>1e-3]**2))+1e-9)
def trim(x, thr=0.004):
    idx = np.where(np.abs(x) > thr)[0]
    a = max(0, idx[0] - int(0.03*SR)); b = min(len(x), idx[-1] + int(0.08*SR))
    return x[a:b]
def quietest(x, t0, t1, win=0.04):
    """time of the quietest point between t0 and t1 (search window centre)"""
    a, b = int(t0*SR), int(t1*SR); w = int(win*SR)
    seg = x[a:b]**2
    e = np.convolve(seg, np.ones(w)/w, 'same')
    return (a + int(np.argmin(e[w:-w]) + w)) / SR if len(e) > 2*w else (t0+t1)/2
def fade(x, n=int(0.012*SR)):
    x = x.copy(); r = np.linspace(0,1,n); x[:n]*=r; x[-n:]*=r[::-1]; return x
def word_idx(words, w, start=0):
    for i in range(start, len(words)):
        if words[i]['w'].lower().strip('.,') == w: return i
    raise KeyError(w)

cta = trim(load('audio/cta.mp3')); spy = trim(load('audio/spy_fix.mp3'))
names = ['01_stop_loss','02_market_cap','03_bull_vs_bear','04_time_decay','05_margin']
report = {}
for n in names:
    x = load(f'audio/{n}.mp3'); words = json.load(open(f'audio/{n}.words.json'))
    ref = rms_db(x)
    # --- CTA: cut in the pause before "For more beginner lessons"
    i = len(words) - 1
    while not (words[i]['w'].lower() == 'for' and words[i+1]['w'].lower() == 'more'): i -= 1
    prev_end, for_start = words[i-1]['e'], words[i]['s']
    cut = quietest(x, prev_end, for_start + 0.02)
    gap = max(0.45, for_start - prev_end)
    c = cta * 10**((ref - rms_db(cta))/20)
    body = x[:int(cut*SR)]
    # --- SPY line (video 3): replace sentence "SPY is a fund ... waves."
    if n == '03_bull_vs_bear':
        j = word_idx(words, 'started')
        k = word_idx(words, 'waves', j)
        a = quietest(x, words[j]['e'], words[j+1]['s'] + 0.02)
        b = quietest(x, words[k]['e'] - 0.02, words[k+1]['s'])
        s2 = spy * 10**((ref - rms_db(spy))/20)
        pre_gap = 0.55; post_gap = 0.5
        body = np.concatenate([fade(x[:int(a*SR)]), np.zeros(int(pre_gap*SR)), fade(s2), np.zeros(int(post_gap*SR)), fade(x[int(b*SR):int(cut*SR)])])
        report['spy_replaced'] = [round(a,2), round(b,2)]
    out = np.concatenate([fade(body), np.zeros(int(gap*SR)), fade(c), np.zeros(int(0.05*SR))])
    save(out, f'audio/{n}.final.wav')
    report[n] = {'cut_at': round(cut,2), 'cta_start': round(len(body)/SR + gap, 2), 'duration': round(len(out)/SR, 2), 'cta_gain_db': round(ref-rms_db(cta),1)}
print(json.dumps(report, indent=1, default=float))
