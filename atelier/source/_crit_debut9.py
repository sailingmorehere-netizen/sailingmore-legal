#!/usr/bin/env python3
"""Tâche 9 : lance le vrai critère sur une COPIE de l'état des objectifs, pour ne pas consommer le progrès
que le contrôle officiel doit constater."""
import os, sys, shutil, runpy
if os.path.exists('/opt/data/state/objectifs.json'):
    shutil.copy('/opt/data/state/objectifs.json', '_objectifs_essai9.json')
os.environ['OBJECTIFS_ETAT'] = os.path.abspath('_objectifs_essai9.json')
sys.argv = ['scripts/verifie_base_champ.py', 'stages.json', 'debut', '480']
runpy.run_path(sys.argv[0], run_name='__main__')
