# Architecture du site — le contrat, une page

Écrit le 24/11/2026, à la demande de Nicolas : « je veux qu'on soit bon et prêt pour coder le site now
en entier ». Ce fichier dit comment le site se construit et se publie. Il ne redit pas le cadrage
(`00-CADRAGE.md`) ni la file des jobs (`JOB-LIST-2026-11-24-v2.md`).

## Le problème mesuré aujourd'hui

- **14 générateurs, une page chacun** (`accueil_site.py`, `bateaux_page.py`, `carte_site.py`,
  `chants_page.py`, `comptes_page.py`, `cours_page.py`, `equivalences_page.py`, `favoris_page.py`,
  `lexique_page.py`, `regates_page.py`, `regles_page.py`, `securite_page.py`, `stages_page.py`,
  `sitemap_site.py`). Chacun écrit sa propre tête HTML → d'où 0 hreflang sur 23 pages, 4 pages
  indexables sans canonical, un sitemap de 11 adresses pour 17 pages indexables.
- **Les six langues sont posées par JavaScript** (`?lang=`). `curl ?lang=de` sert `<html lang="fr">`.
  Google ne voit qu'un site français, tout le travail multilingue est invisible.
- **Deux chemins vers le même objet** : `projets/sailingmore/site/` (maquette) → `cache/rhum/site/`
  (ce qui part) → GitHub API. C'est exactement le défaut de la règle 7 : deux endroits qui écrivent
  la même page finissent par s'écraser.

## La règle du socle

1. **Une seule tête de page**, une fonction partagée appelée par tous les générateurs. Aucun
   générateur n'écrit `<html>`, `<head>`, canonical, hreflang ou og:image à la main.
2. **Une page physique par langue** : `/`, `/de/`, `/en/`, `/es/`, `/it/`, `/pt/`. Les `?lang=` restent
   servis pour ne casser aucun lien existant.
3. **Un seul sitemap**, généré depuis la liste des pages indexables, hreflang compris ; `robots.txt`
   déclare les sitemaps.
4. **Un seul chemin de publication** : construire → copier une fois → publier. Quand on passe chez
   OVH, seule la dernière étape change (FTPS au lieu de l'API GitHub), et elle change **avant** la
   bascule du DNS, pas après.
5. **Un garde-fou** (`C1` du job list) refuse une publication si une page indexable n'a pas de
   canonical, de hreflang ou d'entrée de sitemap. C'est ce qui empêche les trous de se rouvrir.

## Qui fait quoi

Le code est à Claude (décision du 22/11/2026, non rediscutée). Le socle est donc commandé par brief :
`claude/demandes/20261124-1830-socle-du-site-une-tete-pour-toutes-les-pages.json`. Hermes décide,
écrit le brief, vérifie la sortie réelle, publie et rend compte.

## Les comptes et l'admin : sur l'OVH, en PHP et MySQL — tranché le 26/11/2026

Nicolas, mot pour mot : « 3 ». Les comptes, l'admin et l'API des favoris vivent sur l'hébergement OVH
Pro déjà payé (28,66 €/an), en **PHP 8.4 + MySQL**, pas sur Cloudflare Workers + D1.

Vérifié en vrai sur le serveur, pas supposé : un fichier PHP de test déposé à la racine de `www` a
répondu `PHP_OK 8.4.28 mysql=oui pdo=oui img=oui` sur `gydaptz.cluster130.hosting.ovh.net` (fichier
supprimé aussitôt). PHP, MySQL, PDO et GD sont donc là.

Ce que ça change, à dire tout haut : les jobs 500 à 508 de la file de Claude sont écrits pour Cloudflare
Workers + D1 (JavaScript, base D1) et doivent être **réécrits en PHP/MySQL**. Ce n'est pas un détail de
forme, c'est la même architecture que le site — un seul hébergeur, une seule facture, un seul endroit à
sauvegarder — et c'est ce que la règle 7 demande. Ce qui reste à faire de sa main : créer la base MySQL
dans le manager OVH, et ouvrir un compte Brevo gratuit pour les mails de compte.

**La ligne du 24/11 qui disait « petit serveur suisse Infomaniak à 2,70 €/mois, Cloudflare écarté » est
périmée** : l'arbitrage du 26/11 la remplace. Aucun serveur supplémentaire n'est acheté.

**Piège mesuré le 26/11 sur cet hébergement** : un fichier supprimé par FTP reste servi par HTTP plusieurs
minutes (cache devant Apache, `x-iplb-*` dans les en-têtes) — deux fichiers de test supprimés répondaient
encore `200`. Ne jamais conclure « le fichier est encore là » sur un `curl` : vérifier par la liste FTP.

**Exigence du 26/11** : on doit pouvoir **créer son compte avec Google** — même compte que par courriel,
rapproché par l'adresse vérifiée, courriel + mot de passe conservé à côté. Détail et pièges :
`1-direction/comptes-php-mysql-2026-11-26.md`.


## Le référencement sort du générateur, il ne se retouche pas à la main — 26/11/2026

Nicolas, mot pour mot : « pour rendre les pages lisibles par Google, ensuite ça produit auto dans la bonne
config pour qu'on soit lisible en référencement ». Ce n'est donc pas une passe de correction après coup :
**le générateur de pages écrit lui-même** le titre, la description, la canonique, les alternates de langue,
le balisage structuré, le sitemap et les données en HTML — une page mal configurée est un défaut du
générateur, pas un fichier à retoucher. Corollaire : aucune correction SEO ne s'applique au fichier publié
(il est écrasé à la génération suivante), et un contrôle compare la sortie du générateur à ce qui est en
ligne avant publication.

## Ce qui attend une décision de Nicolas

- `00-CADRAGE.md`, question 1 : à quoi sert le site dans un an. Tant qu'elle est ouverte, l'ordre des
  55 jobs est une intuition.

## L'hébergement

Commande OVH **263937753**, passée le 24/11/2026 à 12:39, **validée** : OVHcloud **Pro**, 12 mois,
23,88 € HT et **28,66 € TTC**, installation offerte, aucun domaine dans le panier (pas de transfert).
Échéance **24/11/2027** ; l'offre repasse alors à 9,99 € HT/mois (119,88 €/an) contre 5,99 € en Perso
(71,88 €/an). Quatre rappels d'agenda sont posés les samedis 30/10, 06/11, 13/11 et 20/11/2027, avec
la question du renouvellement et celle de « Video Center Free », gratuit 12 mois seulement.

Publication : `scripts/publier_ovh.py --essai` puis `--publie`, en **FTPS**, source unique
`projets/sailingmore/site/`. Les accès se lisent dans `credentials/ovh-ftp.txt`
(`hote=`, `utilisateur=`, `motdepasse=`, `racine=www`). Le `.fr` reste chez Hostinger jusqu'à ce que
le site tourne chez OVH : on bascule l'enregistrement A, puis on transfère — gratuit, et un an offert.

## Chants (2026-11-26)
`scripts/chants_ajouts.py` (vérification) → `cache/chants/ajouts.json` → `scripts/chants_construire.py`
(seul écrivain de `chants-de-marin.json`) → `scripts/chants_page.py --ecrire` → copie dans
`cache/rhum/site` → `scripts/deployer_ovh.py --prefixe chants-de-marin.html --publie --verifie`.
Contrôles avant envoi : `python3 scripts/chants_dans_la_copie.py`.

Pages de chant (26/11/2026) : `chants_chanson.py` écrit `chant-<id>.html` et
`projets/sailingmore/chants-menu.json` (index du sous-menu) ; appelé par `chants_page.ecrire_page()`,
donc jamais à la main. Après `chants_page.py --ecrire`, la barre du site se pose par
`accueil_site.poser_entete_partout()` — sans elle les pages partent sans menu.
