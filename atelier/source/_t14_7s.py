import re, html, urllib.request
h = urllib.request.urlopen(urllib.request.Request('https://7seassailing.com/schedule-new/', headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read().decode('utf8', 'replace')
b = h[h.find('<body'):]
b = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', b)
t = html.unescape(re.sub(r'<[^>]+>', '\n', b))
L = [x.strip() for x in t.split('\n') if x.strip()]
i = next(k for k, x in enumerate(L) if 'Upcoming Course Schedule' in x)
print(len(L) - i)
print(' | '.join(L[next(k for k, x in enumerate(L) if 'Powerboat & VHF Course' in x):][:130]))
