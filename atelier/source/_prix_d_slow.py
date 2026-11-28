import re, subprocess, html
t = subprocess.run(['curl', '-sL', '--max-time', '20', '-A', 'Mozilla/5.0', 'https://ecoledecroisiereslowlife.com/'], capture_output=True).stdout.decode('utf-8', 'replace')
t = re.sub(r'(?s)<(script|style).*?</\1>', ' ', t)
t = html.unescape(re.sub(r'<[^>]+>', ' ', t)); t = re.sub(r'\s+', ' ', t)
i = t.find('Stage')
print(t[:4500])
