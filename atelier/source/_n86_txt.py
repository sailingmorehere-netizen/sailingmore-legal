import pypdf, pathlib
d = pathlib.Path("/opt/data/cache/claude-nuit/travail/tmp_n86")
r = pypdf.PdfReader(str(d / "rrs.pdf"))
out = []
for i, p in enumerate(r.pages):
    out.append(f"\n=====PAGE {i+1}=====\n" + (p.extract_text() or ""))
(d / "rrs.txt").write_text("".join(out), encoding="utf-8")
print(len(r.pages), sum(len(x) for x in out))
