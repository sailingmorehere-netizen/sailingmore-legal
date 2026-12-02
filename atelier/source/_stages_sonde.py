import subprocess, re, html
for u in ['https://sailingvirgins.com/sailing/beginner', 'https://www.uksa.org/course/yachting/', 'https://ultra-sailing.hr/regatta-schedule-croatia/']:
    r = subprocess.run(['curl', '-sL', '--max-time', '20', '-A', 'Mozilla/5.0', '-w', '\nHTTP %{http_code}', u], capture_output=True)
    t = r.stdout.decode('utf-8', 'ignore')
    print(u, t[-12:].strip(), len(t))
    if 'regatta' in u:
        x = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
        i = x.find('Per person')
        print(x[max(0, i-600):i+900])
    else:
        print(t[:250])
