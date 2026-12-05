#!/usr/bin/env python3
"""Connexion IMAP générique, en lecture seule, pour n'importe quelle boîte.

Chaque compte est décrit par un fichier dans /opt/data/credentials/, au format :

    [secret-masqué]
    port=993
    [secret-masqué]
    motdepasse=...

Le fichier doit être en 600. Rien n'est écrit ailleurs, et la boîte est ouverte en `readonly`.

    python3 imap_compte.py snr
    python3 imap_compte.py snr --cherche "comité"
"""
from __future__ import annotations

import email
import imaplib
import os
import re
import ssl
import sys
from datetime import datetime, timedelta
from email.header import decode_header, make_header

sys.path.insert(0, "/opt/data/scripts")
import gmail_politique as politique  # noqa: E402

CRED = "/opt/data/credentials"


def lire(nom: str) -> dict:
    chemin = os.path.join(CRED, f"mail-{nom}.conf")
    if not os.path.exists(chemin):
        raise SystemExit(f"fichier absent : {chemin}")
    conf = {}
    for ligne in open(chemin, encoding="utf-8"):
        if "=" in ligne:
            cle, valeur = ligne.split("=", 1)
            conf[cle.strip()] = valeur.strip()
    return conf


def connecter(conf: dict):
    m = imaplib.IMAP4_SSL(conf["hote"], int(conf.get("port", 993)),
                          ssl_context=ssl.create_default_context())
    m.login(conf["utilisateur"], conf["motdepasse"])
    return m


def main() -> int:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    nom = sys.argv[1]
    conf = lire(nom)
    m = connecter(conf)
    typ, d = m.select("INBOX", readonly=True)
    print(f"✅ {conf['utilisateur']} — {d[0].decode()} messages dans la réception")

    typ, boites = m.list()
    dossiers = [b.decode(errors="replace").split(' "/" ')[-1].strip('"') for b in (boites or [])]
    print("dossiers :", ", ".join(dossiers[:12]))

    if "--cherche" in sys.argv:
        terme = sys.argv[sys.argv.index("--cherche") + 1]
        typ, rep = m.search(None, f'SUBJECT "{terme}"')
        ids = (rep[0].split() if rep[0] else [])[-15:]
        print(f"\n{len(ids)} message(s) avec « {terme} » dans l'objet :")
        for i in ids:
            typ, dd = m.fetch(i, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])")
            if typ != "OK" or not isinstance(dd[0], tuple):
                continue
            msg = email.message_from_bytes(dd[0][1])
            sujet = str(make_header(decode_header(msg.get("Subject") or "")))
            sujet, _ = politique.masquer(sujet)
            print(f"  {(msg.get('Date') or '')[:16]:<18} {sujet[:62]}")
    m.logout()
    politique.journaliser(f"IMAP {nom} — lecture seule", 0, 0, "connexion")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
