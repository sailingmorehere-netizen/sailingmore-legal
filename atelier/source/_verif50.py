"""Vérifie la tâche 50 dans la copie : SITE_ROOT = la copie, découpe, construction, liste de publication."""
import glob, os, subprocess, sys
copie = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(copie)
env = dict(os.environ, SITE_ROOT=copie)
for cmd in (['scripts/decoupe_cours.py'], ['scripts/accueil_site.py', '--site']):
    r = subprocess.run([sys.executable, *cmd], env=env, capture_output=True, text=True)
    print(cmd, 'rc =', r.returncode, r.stdout[-200:], r.stderr[-400:])
os.environ['SITE_ROOT'] = copie
sys.path.insert(0, 'scripts')
import accueil_site
L = accueil_site.fichiers_a_publier()
fr = sorted(f for f in glob.glob('cours-*.html') if not f[:-5].endswith(('-en', '-de', '-it', '-es', '-pt')))
print(len(fr), 'fr à la racine', 'cours-revision.html' in fr, 'SITE =', accueil_site.SITE)
print('absents de la liste :', [f for f in fr if f not in L])
print('cours-* listés :', sum(1 for f in L if f.startswith('cours-')))
