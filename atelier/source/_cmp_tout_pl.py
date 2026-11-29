import glob, py_compile
for f in sorted(glob.glob('scripts/*.py') + glob.glob('*.py')):
    try:
        py_compile.compile(f, doraise=True)
    except Exception as e:
        print(f, str(e)[:300])
print("fini")
