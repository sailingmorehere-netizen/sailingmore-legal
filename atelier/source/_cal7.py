import re, html, urllib.request
s = urllib.request.urlopen(urllib.request.Request('https://7seassailing.com/schedule-new/', headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read().decode('utf8', 'replace')
t = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', s)
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
for m in ('Mile Builder', 'Powerboat Level 2', 'Day Skipper Motor RYA', 'Coastal Skipper Motor', 'Advanced Powerboat', 'Tender', 'SRC', 'Manoeuvre', 'PWC'):
    i = [x.start() for x in re.finditer(m, t)]
    print('##', m, len(i))
    for k in i[-3:]:
        print('  ', t[max(0, k - 150):k + 150])
