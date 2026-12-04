import os, subprocess, sys
R = os.getcwd()
env = dict(os.environ, SITE_ROOT=R + '/projets/sailingmore/site', SAILINGMORE_RACINE=R)
for a in (['scripts/stages_dans_la_copie.py'], ['scripts/_lance_accueil_copie.py', '--site'],
          ['scripts/verifie_stages_publies.py'], ['scripts/verifie_stages_non_regression.py'],
          ['scripts/verifie_peau_d5.py', 'stages'], ['scripts/verifie_stages_peremption.py'],
          ['scripts/verifie_stages_peremption.py', '75', '600']):
    r = subprocess.run([sys.executable] + a, env=env, capture_output=True, text=True)
    print('==', ' '.join(a), '->', r.returncode)
    print('\n'.join((r.stdout + r.stderr).strip().split('\n')[-6:]))
for f in sorted(os.listdir(R + '/projets/sailingmore/site')):
    if f.startswith('stages') and f.endswith('.html'):
        print(f, os.path.getsize(R + '/projets/sailingmore/site/' + f))
