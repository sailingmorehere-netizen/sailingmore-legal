from pathlib import Path
p = Path('scripts/socle_seo.py'); s = p.read_text(encoding='utf-8')
a = 'for p in re.split(r"(?<=[.!?])\\s+", _propre('
assert s.count(a) == 1
p.write_text(s.replace(a, 'for p in re.split(r"(?<=[.!?])\\s+(?=[A-ZÀ-Þ«])", _propre('), encoding='utf-8')
