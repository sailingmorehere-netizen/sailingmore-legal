# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 22 (30/11/2026) : drapeau hors_offre sur des pages qui ne sont pas des stages, lues en ligne
ce jour (titre + H1). Contrairement à marque_hors_offre_51/info, un « prix » ne protège pas : sur une
grille tarifaire ou une archive, il appartient à un autre produit. Rien n'est supprimé ; idempotent."""
import json, os, sys

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'projets', 'sailingmore', 'stages.json')
GS = 'https://segelschule-grosse-freiheit.de/kurse/'
TT = 'https://tiptopsailing.nl/'
SV = 'https://www.scuolavela.com/it/'
SO = 'https://www.soleil-scuola-nautica.it/'
SF = 'https://seafarersailing.co.uk/'
RW = 'https://www.segelschule-rueckenwind.de/alle-kurse-termine-und-preise/pruefungstermine/'
CNP = 'https://www.cnportitxol.info/'
MOTIFS = {
    'bon cadeau, paiement ou adhésion': [
        GS + 'gutschein/', 'https://ventdularge.org/formation-voilier/adhesion-annuelle-ventdularge/',
        'https://www.solentboattraining.co.uk/rya-shorebased-courses/vhf-course-top-up-payment'],
    'grille tarifaire ou calendrier': [
        GS + 'termine/', 'https://www.oltremare.it/costo-dei-corsi/',
        'https://www.oltremare.it/calendario-corsi-e-allenamenti/', TT + 'zeezeilen/tarieven/',
        RW + 'in-wolgast/', RW + 'in-mecklenburg-vorpommern/'],
    'location de bateau, pas un stage': [
        SV + 'tariffe/noleggio-giornaliero-barche-a-vela/', 'https://alturavela.it/noleggio/noleggio-barca-a-vela/',
        'https://segelschule-ueberlingen.de/sailart-20-mira-neu-in-2015/', 'https://www.neilson.co.uk/sailing/our-yachts'],
    'rubrique, index ou archive': [
        'https://www.compagniadellavela.org/scuola-vela/', 'https://plymsail.co.uk/courses/',
        'https://plymsail.co.uk/courses/the-rya-scheme/', 'https://plymsail.co.uk/courses-ashore/',
        'https://sailway.es/categoria-producto/escuela-de-titulaciones-nauticas/',
        'https://sailway.es/categoria-producto/experiencias/', SO + 'project-type/corsi-vela/',
        SV + 'scuola-vela/corsi-con-alloggio/', SV + 'scuola-vela/corsi-cabinati/', SV + 'scuola-vela/corsi-derive/',
        SF + 'rya-training-centres/yachtmaster-scheme/', SF + 'rya-training-centres/specialist-courses/',
        TT + 'zeilvakanties/', TT + 'zeilvakanties/flottielje-zeilen/', TT + 'flottielje-zeilen-griekenland/',
        TT + 'zeilvakanties/meezeilen/', TT + 'zeilvakanties/griekenland-meezeilen/', TT + 'zeilvakanties/nederland/',
        TT + 'zeilschool/theorie/', TT + 'zeilschool/zeilschool-aanbiedingen/', TT + 'zeilvakantie-griekenland/',
        'https://www.segelschule-weber.de/Funkkurse', 'https://www.segelschule-weber.de/Motorbootkurse',
        'https://segelschule-ueberlingen.de/last-minute-angebote/'],
    'information, actualité ou outil': [
        GS + 'entscheidungshilfe/', SF + 'general-information/', SV + 'scuola-vela/la-base/',
        TT + 'zeilschool/verhalen/', CNP + 'regatas/',
        CNP + 'el-club-nautic-portitxol-acoge-el-campeonato-de-espana-de-embarcacion-fondeada-masters/',
        'https://www.rcmarsc.es/escuela-de-vela/unete-a-nuestro-equipo-de-regatas',
        SO + 'corsi/quiz-patente-nautica-on-line-simulazione-esame/', SO + 'corsi/quiz-patentino-nautico-d1-on-line/'],
}
LIENS = {u: m for m, l in MOTIFS.items() for u in l}


def principal():
    txt = open(F, encoding='utf-8').read()
    d = json.loads(txt)
    fmt = next(((i, a) for i in (None, 1, 2, 4) for a in (False, True)
                if json.dumps(d, indent=i, ensure_ascii=a) == txt.rstrip('\n')), None)
    if fmt is None:
        sys.exit('format JSON non reproductible, abandon')
    vus, n = set(), 0
    for o in d['offres']:
        if o.get('lien') in LIENS:
            vus.add(o['lien'])
            if not o.get('hors_offre'):
                o['hors_offre'] = True
                o['hors_offre_motif'] = LIENS[o['lien']] + ' (tâche 22, 30/11/2026)'
                n += 1
                print(o['ecole'], '|', o['titre'][:60], '|', o.get('prix_eur'))
    open(F, 'w', encoding='utf-8').write(
        json.dumps(d, indent=fmt[0], ensure_ascii=fmt[1]) + ('\n' if txt.endswith('\n') else ''))
    print('liens visés', len(LIENS), '| trouvés', len(vus), '| marqués', n)
    print('absents :', sorted(set(LIENS) - vus))


if __name__ == '__main__':
    principal()
