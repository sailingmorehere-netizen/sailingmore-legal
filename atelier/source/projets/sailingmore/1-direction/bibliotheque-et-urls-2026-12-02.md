# Bibliothèque, URLs anglaises, bandeau — tranché le 02/12/2026

Nicolas, 02/12/2026 :

> « Trouve un nom de lien en anglais pour la bibliothèque. La même pour les autres, l'URL doit plutôt
> être en anglais. On peut encore casser les liens, je n'ai pas fait la promo du site. »
> « Les bateaux vont aussi dans bibliothèque et doivent avoir une page à eux si ce n'est pas le cas. »
> « Simulateur tu le classes dans les cours. »

## La règle de nommage

**Une adresse de page s'écrit en anglais, toujours.** Le nom affiché reste dans la langue du visiteur
(« Bibliothèque », « Library », « Bibliothek ») ; seul le chemin est anglais, une fois pour toutes.
Motifs en anglais courant, pas de traduction littérale : `shanties`, pas `sailor-songs`.

## La carte des adresses

Dix entrées de menu deviennent sept, la bibliothèque absorbe ses six familles.

| page | adresse |
|---|---|
| Accueil | `/` |
| Stages de voile | `/courses/` |
| Comparateur de stages | `/courses/compare/` |
| Écoles | `/schools/` puis `/schools/<ecole>/` |
| Team building | `/team-building/` |
| Calendrier des régates | `/regattas/` |
| Cours théoriques | `/theory/` puis `/theory/<lecon>/` |
| Simulateur de priorités | section de `/theory/`, ancre `#simulateur` |
| Bourse aux équipiers | `/crew/` |
| **Bibliothèque** | `/library/` |
| — Bateaux | `/library/boats/` puis `/library/boats/<bateau>/` |
| — Lexique | `/library/glossary/` |
| — Ports du monde | `/library/ports/` puis `/library/ports/<port>/` |
| — Chants de marins | `/library/shanties/` puis `/library/shanties/<chant>/` |
| — Pavillons | `/library/flags/` |
| — Règles de course | `/library/racing-rules/` |
| Permis en Europe | `/licence/` |
| Équivalences de permis | `/licence/equivalences/` |
| Références | `/references/` |
| Annonceurs | `/advertise/` |
| Qui sommes-nous | `/about/` |
| Mentions légales | `/legal/` |
| Confidentialité | `/privacy/` |
| Connexion / inscription / compte / favoris | `/login/` `/signup/` `/account/` `/favorites/` |

Anciennes adresses : redirection 301 vers la nouvelle, jamais un 404. `carte.html` renvoie vers
`/library/ports/`, `jeux.html` vers `/` (décision du 26/11, jamais appliquée).

## Deux écarts mesurés aujourd'hui

1. **Les bateaux n'ont pas de page d'index.** `bateaux.html` est la nomenclature dessinée (9 profils),
   pas la liste des 1 747 fiches de `site/bateaux/` : aucun lien ne mène à elles. Elles existent et
   sont invisibles.
2. **Les règles de course sont dans la bibliothèque** (décidé aujourd'hui) alors que le menu du 26/11
   les mettait en section de la page des cours. Aujourd'hui prime : `regles-de-course.html` va en
   bibliothèque, `/library/racing-rules/`. Seul le simulateur reste dans les cours.

## Précisions du même jour, après-midi

- **La nomenclature des bateaux va dans les cours**, pas dans la bibliothèque : « Pour les bateaux
  nomenclature c'est pour les cours ! » Le sujet existe déjà — la leçon « Le bateau et son vocabulaire ».
  La nomenclature y devient une section (ancre `#nomenclature`), avec ses neuf dessins. Une seule page
  pour un seul sujet.
- **Les fiches bateaux (1 747) restent en bibliothèque** : `/library/boats/`, avec leur page d'index.
- **Les règles de course vivent en deux endroits, et c'est voulu** : un cours (`/theory/racing-rules/`)
  qui explique, et une page de référence en bibliothèque (`/library/racing-rules/`) qui donne le texte
  et les procédures. Les deux montrent les mêmes exemples de procédure : départ, manche annulée, retour
  à terre, rappel, pénalités. Un cours qui explique et une page qu'on consulte ne se remplacent pas.
- **Une webcam et une photo par fiche port : non prioritaire.** À essayer, jamais obligatoire ; une
  fiche sans webcam reste bonne. Posé en demande à Claude, priorité 3.
- **Les stories** : huit pages d'archive des sept feuilles publiées chaque soir sur Instagram et
  Facebook (19 au 29 novembre). Elles ne sont liées par aucun menu, elles doivent porter le bandeau et
  être traduites comme le reste (traduction non prioritaire, bandeau prioritaire).

## Trois précisions de plus, 02/12

- **La webcam se contrôle une fois par mois**, pas chaque semaine. Corrigé dans le brief.
- **Les schémas des cours, c'est Nicolas qui les posera**, quand il reverra le contenu. Le code lui
  prépare l'emplacement : une zone « schémas » par leçon, alimentée par `site/data/cours-schemas.json`
  et le dossier `site/schemas/` — il dépose l'image, ajoute une ligne, elle apparaît. Pas de HTML à
  toucher, pas de zone vide quand il n'y a pas de schéma.
- **Le RS Quest a sa nomenclature dans les cours** : c'est le bateau du club, il doit être dessiné pièce
  par pièce dans la leçon « Le bateau et son vocabulaire », à côté de la nomenclature générale. Cotes et
  gréement repris de `site/bateaux/rs-quest.html`, rien d'inventé.
- **Trou constaté le même jour** : aucune page du site ne dit ce qu'est le retour à terre — ni `AP
  au-dessus de A`, ni `N au-dessus de A` (« plus de course aujourd'hui, rentrée au port »). Les 42
  pavillons expliquent leur sens en course, pas la combinaison. C'est exactement le manque que la page
  des procédures doit combler.

## La page ne s'appelle pas « procédure de départ », 02/12

- **Nom retenu : « Cas de régate », adresse anglaise `/library/race-situations/`.** « Cas de départ »
  serait trop étroit : la page traite aussi la bouée, l'arrivée, l'annulation, la pénalité. En anglais,
  « race situations » plutôt que « starting procedure » — c'est ce que tape un débutant qui cherche
  « qu'est-ce que je fais quand le comité hisse N au-dessus de A », et ça ne promet pas un mode d'emploi
  de départ.
- **La procédure de départ n'est plus une page, c'est la première section** de celle-ci : les cinq
  minutes en quatre cartes (5:00 / 4:00 / 1:00 / 0:00), puis les cas classés par moment de course.
- **Claude reçoit la chasse aux cas** : un maximum de situations avec pavillons, toutes sourcées (RRS
  2025-2028, Case Book numéroté, Race Signals), pour nourrir à la fois cette page et les cours. Un cas
  sans référence ne s'écrit pas. Demande posée le 02/12 à 10 h 37.
- **Maquette validée dans sa forme** : `cache/documents/cas-de-regate-apercu.html`.

## Les états de pavillon, 02/12

Trois états, pas deux — c'est la notation officielle des Race Signals : **↑ hissé**, **↓ amené**, et
**⟳ reste en l'air** jusqu'à ce qu'on l'amène. La page doit l'enseigner comme un vocabulaire constant,
parce que c'est ce qu'on lit sur l'eau : ce n'est pas « un pavillon est là », c'est « depuis quand ».
Mise en page retenue : à trancher par Nicolas parmi trois maquettes D5 (`cache/documents/d5-a|b|c.html`).
