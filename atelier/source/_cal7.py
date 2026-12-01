import re, html, urllib.request
h = urllib.request.urlopen(urllib.request.Request('https://7seassailing.com/schedule-new/', headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read().decode('utf8', 'replace')
h = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', h)
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h)))
i = t.find('Upcoming Course Schedule')
print(t[i:i+6000])
