#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Page « Qui sommes-nous ? » — une seule source (tâche 79, contenu validé par Nicolas le 26/11/2026).

    python3 scripts/qui_sommes_nous_page.py     # écrit projets/sailingmore/site/qui-sommes-nous.html

La barre (nom cliquable vers l'accueil, menu, langues) est posée par la construction
(`accueil_site.poser_entete_partout`), les balises de langue par `tete_page.passer`.
Les six langues servies sont dans le HTML, `<span data-l="xx">` : le français est visible par défaut,
le script montre la langue de `<html lang>`. Jamais un mot sur le club de voile ni sur l'emploi de
Nicolas ; seuls les chiffres relevés le 26/11/2026 sont affichés.
"""
from __future__ import annotations

import json
import sys
from html import escape
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import jsonld  # noqa: E402

SITE = ICI.parent / "projets" / "sailingmore" / "site"
URL = "https://sailingmore.fr"
PAGE = "qui-sommes-nous.html"
LANGUES = ["fr", "en", "de", "it", "es", "pt"]
BOITE = ("hello.sailingmore", "gmail.com")          # la boîte officielle (déjà celle du site)

# Chiffres relevés sur le site le 26/11/2026 — ne pas en ajouter d'autres.
CHIFFRES = {"epreuves": 920, "offres": 725, "ecoles": 63, "ports": 18417, "termes": 505}


def n(v: int, l: str) -> str:
    sep = {"fr": " ", "pt": " ", "en": ",", "de": ".", "it": ".", "es": "."}[l]
    s = f"{v:,}".replace(",", sep)
    # l'espagnol n'écrit pas le séparateur sous 10 000, l'italien non plus : sans effet ici (≥ 18 417)
    return s


T = {
 "titre": {
  "fr": "Qui sommes-nous ?", "en": "About us", "de": "Über uns",
  "it": "Chi siamo", "es": "Quiénes somos", "pt": "Quem somos"},
 "desc": {
  "fr": "Sailing More : plateforme d'échange et d'information pour les passionnés de voile — régates d'Europe, stages, ports, lexique. Écrit par Nicolas Baudu ; comment lui écrire.",
  "en": "Sailing More: an exchange and information platform for sailing enthusiasts — European regattas, courses, ports, glossary. Written by Nicolas Baudu; how to write to him.",
  "de": "Sailing More: Austausch- und Informationsplattform für Segelbegeisterte — Regatten in Europa, Kurse, Häfen, Lexikon. Geschrieben von Nicolas Baudu; so erreichen Sie ihn.",
  "it": "Sailing More: piattaforma di scambio e informazione per gli appassionati di vela — regate d'Europa, corsi, porti, lessico. Scritto da Nicolas Baudu; come scrivergli.",
  "es": "Sailing More: plataforma de intercambio e información para los apasionados de la vela — regatas de Europa, cursos, puertos, léxico. Escrito por Nicolas Baudu; cómo escribirle.",
  "pt": "Sailing More: plataforma de troca e informação para os apaixonados pela vela — regatas da Europa, cursos, portos, léxico. Escrito por Nicolas Baudu; como lhe escrever."},
 "ouverture": {
  "fr": "Sailing More est une plateforme d'échange et d'information pour les passionnés de voile : le calendrier des régates d'Europe, les stages des écoles, les ports et le vocabulaire du bord au même endroit — et chaque épreuve mène à l'école où apprendre, au port où dormir.",
  "en": "Sailing More is an exchange and information platform for sailing enthusiasts: the calendar of European regattas, the courses of the sailing schools, the ports and the vocabulary of life aboard in one place — and every race leads to the school where you can learn and the port where you can sleep.",
  "de": "Sailing More ist eine Austausch- und Informationsplattform für Segelbegeisterte: der Kalender der Regatten in Europa, die Kurse der Segelschulen, die Häfen und das Bordvokabular an einem Ort — und jede Regatta führt zur Schule, wo man lernt, und zum Hafen, wo man schläft.",
  "it": "Sailing More è una piattaforma di scambio e informazione per gli appassionati di vela: il calendario delle regate d'Europa, i corsi delle scuole, i porti e il vocabolario di bordo nello stesso posto — e ogni regata porta alla scuola dove imparare, al porto dove dormire.",
  "es": "Sailing More es una plataforma de intercambio e información para los apasionados de la vela: el calendario de regatas de Europa, los cursos de las escuelas, los puertos y el vocabulario de a bordo en un mismo lugar — y cada prueba lleva a la escuela donde aprender, al puerto donde dormir.",
  "pt": "Sailing More é uma plataforma de troca e informação para os apaixonados pela vela: o calendário das regatas da Europa, os cursos das escolas, os portos e o vocabulário de bordo no mesmo lugar — e cada prova leva à escola onde aprender, ao porto onde dormir."},
 "h_chiffres": {
  "fr": "Le site en chiffres", "en": "The site in figures", "de": "Die Website in Zahlen",
  "it": "Il sito in cifre", "es": "El sitio en cifras", "pt": "O site em números"},
 "releve": {
  "fr": "Chiffres relevés sur le site le 26 novembre 2026.",
  "en": "Figures taken from the site on 26 November 2026.",
  "de": "Zahlen, auf der Website erhoben am 26. November 2026.",
  "it": "Cifre rilevate sul sito il 26 novembre 2026.",
  "es": "Cifras tomadas del sitio el 26 de noviembre de 2026.",
  "pt": "Números recolhidos no site em 26 de novembro de 2026."},
 "h_qui": {
  "fr": "Qui l'écrit", "en": "Who writes it", "de": "Wer schreibt", "it": "Chi lo scrive",
  "es": "Quién lo escribe", "pt": "Quem escreve"},
 "qui_av": {
  "fr": "Le site est écrit par", "en": "The site is written by", "de": "Die Website wird geschrieben von",
  "it": "Il sito è scritto da", "es": "El sitio lo escribe", "pt": "O site é escrito por"},
 "qui_ap": {
  "fr": ". Son nom est un lien : il écrit directement à la boîte officielle du site.",
  "en": ". The name is a link: it writes straight to the site's official mailbox.",
  "de": ". Der Name ist ein Link: Er führt direkt zum offiziellen Postfach der Website.",
  "it": ". Il nome è un link: scrive direttamente alla casella ufficiale del sito.",
  "es": ". El nombre es un enlace: escribe directamente al buzón oficial del sitio.",
  "pt": ". O nome é uma ligação: escreve diretamente para a caixa oficial do site."},
 "h_form": {
  "fr": "Nous écrire", "en": "Write to us", "de": "Schreiben Sie uns", "it": "Scriveteci",
  "es": "Escríbanos", "pt": "Escreva-nos"},
 "form_intro": {
  "fr": "Une question, une correction, un partenariat : le message arrive dans la boîte officielle du site, et vous recevez un accusé de réception.",
  "en": "A question, a correction, a partnership: your message reaches the site's official mailbox, and you receive an acknowledgement.",
  "de": "Eine Frage, eine Korrektur, eine Partnerschaft: Die Nachricht erreicht das offizielle Postfach der Website, und Sie erhalten eine Empfangsbestätigung.",
  "it": "Una domanda, una correzione, una collaborazione: il messaggio arriva nella casella ufficiale del sito e ricevete una conferma di ricezione.",
  "es": "Una pregunta, una corrección, una colaboración: el mensaje llega al buzón oficial del sitio y usted recibe un acuse de recibo.",
  "pt": "Uma pergunta, uma correção, uma parceria: a mensagem chega à caixa oficial do site e você recebe uma confirmação de receção."},
 "nom": {"fr": "Votre nom", "en": "Your name", "de": "Ihr Name", "it": "Il vostro nome", "es": "Su nombre", "pt": "O seu nome"},
 "mail": {"fr": "Votre adresse e-mail", "en": "Your email address", "de": "Ihre E-Mail-Adresse",
          "it": "Il vostro indirizzo e-mail", "es": "Su correo electrónico", "pt": "O seu endereço de e-mail"},
 "msg": {"fr": "Votre message", "en": "Your message", "de": "Ihre Nachricht",
         "it": "Il vostro messaggio", "es": "Su mensaje", "pt": "A sua mensagem"},
 "robot": {"fr": "Je ne suis pas un robot", "en": "I am not a robot", "de": "Ich bin kein Roboter",
           "it": "Non sono un robot", "es": "No soy un robot", "pt": "Não sou um robô"},
 "envoyer": {"fr": "Envoyer le message →", "en": "Send the message →", "de": "Nachricht senden →",
             "it": "Invia il messaggio →", "es": "Enviar el mensaje →", "pt": "Enviar a mensagem →"},
 "note": {
  "fr": "Rien n'est stocké sur le site : le message est transmis à la boîte officielle, puis il n'en reste pas de copie ici.",
  "en": "Nothing is stored on the site: the message is forwarded to the official mailbox and no copy stays here.",
  "de": "Auf der Website wird nichts gespeichert: Die Nachricht wird an das offizielle Postfach weitergeleitet, eine Kopie bleibt hier nicht zurück.",
  "it": "Nulla viene conservato sul sito: il messaggio è inoltrato alla casella ufficiale e qui non ne resta copia.",
  "es": "No se guarda nada en el sitio: el mensaje se reenvía al buzón oficial y aquí no queda copia.",
  "pt": "Nada é guardado no site: a mensagem é encaminhada para a caixa oficial e não fica cópia aqui."},
 "auto": {
  "fr": "Bonjour, votre message à Sailing More est bien arrivé. Nicolas vous répond dès que possible.",
  "en": "Hello, your message to Sailing More has arrived. Nicolas will reply as soon as possible.",
  "de": "Guten Tag, Ihre Nachricht an Sailing More ist angekommen. Nicolas antwortet so bald wie möglich.",
  "it": "Buongiorno, il vostro messaggio a Sailing More è arrivato. Nicolas risponderà il prima possibile.",
  "es": "Hola, su mensaje a Sailing More ha llegado. Nicolas le responderá lo antes posible.",
  "pt": "Olá, a sua mensagem para o Sailing More chegou. O Nicolas responde assim que possível."},
}

# Les cinq chiffres : gabarit par langue, {n} = nombre déjà formaté.
LIGNES = [
 ("epreuves", {"fr": "épreuves à venir", "en": "upcoming races", "de": "kommende Regatten",
               "it": "regate in programma", "es": "pruebas próximas", "pt": "provas por vir"}),
 ("offres", {"fr": "offres de stage dans {ecoles} écoles", "en": "course offers in {ecoles} schools",
             "de": "Kursangebote in {ecoles} Schulen", "it": "offerte di corso in {ecoles} scuole",
             "es": "ofertas de curso en {ecoles} escuelas", "pt": "ofertas de curso em {ecoles} escolas"}),
 ("ports", {"fr": "ports, marinas et mouillages", "en": "ports, marinas and anchorages",
            "de": "Häfen, Marinas und Ankerplätze", "it": "porti, marina e ormeggi",
            "es": "puertos, marinas y fondeaderos", "pt": "portos, marinas e fundeadouros"}),
 ("termes", {"fr": "termes de lexique", "en": "glossary terms", "de": "Lexikonbegriffe",
             "it": "termini di lessico", "es": "términos de léxico", "pt": "termos de léxico"}),
]


def spans(d: dict, bloc=None) -> str:
    """Les six textes d'une phrase ; le français seul est visible sans script."""
    out = []
    for l in LANGUES:
        txt = d[l] if bloc is None else bloc(l)
        out.append(f'<span data-l="{l}"{"" if l == "fr" else " hidden"}>{txt}</span>')
    return "".join(out)


def esc(d: dict) -> dict:
    return {l: escape(v, quote=False) for l, v in d.items()}


def _ligne(cle: str, modele: dict):
    def f(l: str) -> str:
        txt = escape(modele[l], quote=False).replace("{ecoles}", n(CHIFFRES["ecoles"], l))
        return f"<strong>{n(CHIFFRES[cle], l)}</strong> {txt}"
    return f


def jsonld_bloc() -> str:
    org = jsonld.organisation()
    org["contactPoint"] = {"@type": "ContactPoint", "contactType": "customer support",
                           "email": "@".join(BOITE), "availableLanguage": ["fr", "en", "de", "it", "es", "pt"]}
    about = {"@type": "AboutPage", "name": f"{T['titre']['fr']} — Sailing More", "url": f"{URL}/{PAGE}",
             "inLanguage": "fr", "about": {"@id": jsonld.ORG_ID},
             "author": {"@type": "Person", "name": "Nicolas Baudu", "email": "@".join(BOITE)}}
    return jsonld.bloc(jsonld.fil(PAGE, T["titre"]["fr"]), org, about)


CSS = """:root{--fond:#0a1a2b;--creme:#eef3f7;--gris:#9db2c6;--rouge:#e23a3e;--teal:#7ed6d6}
*{box-sizing:border-box}
body{margin:0;background:var(--fond);color:var(--creme);font-family:system-ui,-apple-system,"Helvetica Neue",Arial,sans-serif;line-height:1.6;-webkit-font-smoothing:antialiased}
.page{max-width:42rem;margin:0 auto;padding:2rem 1.2rem 3.5rem}
h1{font-size:clamp(1.8rem,6vw,2.6rem);font-weight:300;line-height:1.05;margin:.4rem 0 .6rem;letter-spacing:-.01em}
.filet{height:1px;max-width:16rem;background:linear-gradient(90deg,var(--rouge) 0 34%,rgba(255,255,255,.18) 34% 100%);margin:1rem 0 1.4rem}
.intro{color:#dbe6ef;font-size:1.1rem;margin:0 0 1.6rem}
h2{font-size:1.05rem;font-weight:600;letter-spacing:.02em;margin:2rem 0 .5rem}
p{margin:.6rem 0}
a{color:var(--teal)}
ul.chiffres{list-style:none;margin:.5rem 0 .4rem;padding:0;display:grid;gap:.4rem}
ul.chiffres li{margin:0;padding:.55rem .8rem;border-left:2px solid var(--rouge);background:rgba(255,255,255,.03)}
ul.chiffres strong{font-size:1.15rem;color:#fff}
.contact{margin-top:2.4rem;padding:1.2rem 1.1rem;border:1px solid rgba(126,214,214,.22);border-radius:.7rem;background:rgba(255,255,255,.03)}
.contact h2{margin-top:0}
form{display:grid;gap:.7rem;margin-top:.8rem}
label{display:grid;gap:.3rem;font-size:.82rem;letter-spacing:.06em;text-transform:uppercase;color:var(--gris)}
label.case{display:flex;align-items:center;gap:.6rem;text-transform:none;letter-spacing:0;font-size:.92rem;color:var(--creme)}
label.case input{width:auto}
input,textarea{font:inherit;font-size:.95rem;color:var(--creme);background:rgba(6,16,32,.75);border:1px solid rgba(238,243,247,.22);border-radius:.45rem;padding:.6rem .7rem;width:100%}
input:focus,textarea:focus{outline:none;border-color:var(--teal)}
textarea{min-height:7rem;resize:vertical}
.miel{position:absolute;left:-9999px;width:1px;height:1px;opacity:0}
button{font:inherit;font-weight:700;font-size:.95rem;cursor:pointer;border:0;border-radius:.45rem;padding:.7rem 1.1rem;background:var(--teal);color:#06202b;justify-self:start}
button:hover{background:#a2e6e6}
.note{color:var(--gris);font-size:.78rem;margin:.6rem 0 0}
.pied{margin-top:2.6rem;padding-top:1rem;border-top:1px solid rgba(238,243,247,.12);color:var(--gris);font-size:.8rem;display:flex;flex-wrap:wrap;gap:.4rem 1rem}
.pied a{color:var(--gris)}"""

JS = """(function(){
var l=(document.documentElement.lang||'fr').slice(0,2).toLowerCase();
var A=%(auto)s;
document.querySelectorAll('[data-l]').forEach(function(e){e.hidden=e.getAttribute('data-l')!==(A[l]?l:'fr');});
var f=document.querySelector('form.kit-form');
if(f){f.action='https://formsubmit.co/'+f.dataset.a+'@'+f.dataset.b;
 var r=f.querySelector('[name=_autoresponse]');if(r)r.value=A[l]||A.fr;
 var t=f.querySelector('[name=jeton]');if(t)t.value=String(Date.now());
 f.addEventListener('submit',function(e){var c=f.querySelector('[name=robot]');
  if(!c||!c.checked||Date.now()-Number(t.value)<2000){e.preventDefault();}});}
document.querySelectorAll('a.nom-mail').forEach(function(a){a.href='mailto:'+a.dataset.a+'@'+a.dataset.b;});
})();"""


def construire() -> str:
    fr = {k: v["fr"] for k, v in T.items()}
    lignes = "\n".join(f"<li>{spans(None, _ligne(c, m))}</li>" for c, m in LIGNES)
    b = BOITE
    html = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(fr['titre'])} — Sailing More</title>
<link rel="canonical" href="{URL}/{PAGE}">
<meta name="description" content="{escape(fr['desc'], quote=True)}">
<meta property="og:title" content="{escape(fr['titre'])} — Sailing More">
<meta property="og:description" content="{escape(fr['desc'], quote=True)}">
<meta property="og:url" content="{URL}/{PAGE}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Sailing More">
<meta property="og:image" content="{URL}/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
{jsonld_bloc()}
<style>
{CSS}
</style>
</head>
<body>
<main class="page">
<h1>{spans(esc(T['titre']))}</h1>
<div class="filet"></div>
<p class="intro">{spans(esc(T['ouverture']))}</p>

<h2>{spans(esc(T['h_chiffres']))}</h2>
<ul class="chiffres">
{lignes}
</ul>
<p class="note">{spans(esc(T['releve']))}</p>

<h2>{spans(esc(T['h_qui']))}</h2>
<p>{spans(None, lambda l: escape(T['qui_av'][l], quote=False) + ' <a class="nom-mail" href="#ecrire" data-a="' + b[0] + '" data-b="' + b[1] + '">Nicolas Baudu</a>' + escape(T['qui_ap'][l], quote=False))}</p>

<section class="contact" id="ecrire">
<h2>{spans(esc(T['h_form']))}</h2>
<p>{spans(esc(T['form_intro']))}</p>
<form class="kit-form" method="POST" action="" data-a="{b[0]}" data-b="{b[1]}">
<input type="hidden" name="_subject" value="Message depuis sailingmore.fr">
<input type="hidden" name="_template" value="table">
<input type="hidden" name="_captcha" value="false">
<input type="hidden" name="_next" value="{URL}/merci.html">
<input type="hidden" name="_autoresponse" value="{escape(T['auto']['fr'], quote=True)}">
<input type="hidden" name="jeton" value="">
<input class="miel" type="text" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true">
<label>{spans(esc(T['nom']))}<input name="nom" required autocomplete="name"></label>
<label>{spans(esc(T['mail']))}<input name="email" type="email" required autocomplete="email" inputmode="email"></label>
<label>{spans(esc(T['msg']))}<textarea name="message" required></textarea></label>
<label class="case"><input type="checkbox" name="robot" required>{spans(esc(T['robot']))}</label>
<button type="submit">{spans(esc(T['envoyer']))}</button>
</form>
<p class="note">{spans(esc(T['note']))}</p>
</section>

<div class="pied">
<a href="/mentions-legales.html">Mentions légales</a>
<a href="/confidentialite.html">Confidentialité</a>
<a href="/delete.html">Supprimer mes données</a>
<a href="/annonceurs.html">Annonceurs</a>
</div>
</main>
<script>{JS % {'auto': json.dumps(T['auto'], ensure_ascii=False)}}</script>
</body>
</html>
"""
    return html


if __name__ == "__main__":
    (SITE / PAGE).write_text(construire(), encoding="utf-8")
    print("écrit", SITE / PAGE)
