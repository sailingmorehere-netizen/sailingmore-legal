import urllib.request, pathlib, sys
d = pathlib.Path("/opt/data/cache/claude-nuit/travail/tmp_n86"); d.mkdir(exist_ok=True)
u = "https://www.sailing.org/wp-content/uploads/2026/04/2025-2028-RRS-with-Changes-and-Corrections.pdf"
try:
    r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60)
    b = r.read(); (d / "rrs.pdf").write_bytes(b); print(len(b), b[:8])
except Exception as e:
    print("ECHEC", e)
try:
    import pypdf; print("pypdf ok")
except Exception as e:
    print("pas de pypdf", e)
