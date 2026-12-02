import json
B = 'projets/sailingmore/'
L = json.load(open(B + 'regates.json', encoding='utf-8'))['regates']
for e in L:
    if not e.get('lien') and e['club'] in ('Yacht Club de Monaco', 'Société Nautique de Genève', 'Société Nautique de Saint-Tropez', 'Cercle de la Voile de Vidy'):
        print(e['nom'], e['debut'], e['club'])
