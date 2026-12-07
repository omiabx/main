import re,sys
t=open(sys.argv[1]).read()
heads=re.findall(r'^## (.+)$',t,re.M)
blocks=re.findall(r'<!--SCRIPT-->\n(.*?)\n<!--/SCRIPT-->',t,re.S)
CTA="More breakdowns like this live in the free Xtrades server. Link's in the caption."
BAN=[r'—',r'–',r'\?',r"\bit'?s not\b.*\bit'?s\b",r"\bnot just\b",r"here'?s the",r"\bkicker\b",r"let'?s dive",r"\bdelve",r"\blandscape\b",r"game.?changer",r"only time will tell",r"\bthe result\b",r"\bbottom line\b",r"\bin short\b",r"\bat the end of the day\b",r"\blesson\b",r"\bremember\b"]
for h,b in zip(heads,blocks):
    print('='*60);print(h)
    lines=[l for l in b.split('\n') if l.strip()]
    body=' '.join(lines)
    words=len(re.findall(r"[A-Za-z0-9'&-]+",body.replace('S&P','S and P')))
    print(f'words={words}  est@165wpm={words/165*60:.0f}s  @150wpm={words/150*60:.0f}s')
    issues=[]
    if lines[-1]!=CTA: issues.append('CTA not exact / not last')
    if not any(re.fullmatch(r"My bias on [A-Z]+ is (bullish|bearish) into [A-Z][a-z]+ [a-z-]+\.",l) for l in lines): issues.append('bias line missing/malformed')
    bi=[i for i,l in enumerate(lines) if l.startswith('My bias')][0]
    if not any("I'm wrong" in l for l in lines[bi:]): issues.append('no "wrong" line after bias')
    if not re.search(r'\d|percent|dollars',lines[0].replace('three for one','')) and not re.search(r'(one|two|three|four|five|six|seven|eight|nine|ten|twenty|hundred|half)',lines[0]): issues.append('hook has no hard number')
    for p in BAN:
        for l in lines:
            if re.search(p,l,re.I): issues.append(f'banned /{p}/: {l}')
    sents=[s.strip() for s in re.split(r'(?<=[.!])\s+',body) if s.strip()]
    for s in sents:
        n=len(s.split())
        if n<6 and s not in ("Link's in the caption.",): issues.append(f'short sentence ({n}w): {s}')
        if re.search(r'\b\w+, \w+(?: \w+)?, and \w+',s): issues.append(f'possible list-of-three: {s}')
        if n>30: issues.append(f'long sentence ({n}w): {s}')
    print('PASS' if not issues else '\n'.join('  ! '+i for i in issues))
