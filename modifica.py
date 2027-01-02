#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CASPA — Editor visuale dei testi del sito.

Uso (dalla cartella del sito):
    python3 modifica.py

Si apre nel browser una pagina con tutti i testi del sito, divisi per sezione.
Si scrive nei campi (italiano a sinistra, inglese a destra) e si preme
"Salva modifiche": i file del sito vengono aggiornati automaticamente.

Non serve installare nulla: usa solo Python 3 (già presente su Linux).
Opzioni:  python3 modifica.py [porta] [--no-browser]
"""

import html
import json
import re
import sys
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
I18N = ROOT / "assets" / "js" / "i18n.js"
CONFIG = ROOT / "assets" / "js" / "config.js"
PAGES = ["index.html", "projects.html", "training.html", "operations.html", "university.html", "notes.html", "contact.html"]


# --------------------------------------------------------------------------
# Etichette leggibili per i campi
# --------------------------------------------------------------------------

SUFFIX = {
    "title": "Titolo",
    "desc": "Descrizione",
    "text": "Testo",
    "lead": "Introduzione",
    "kicker": "Etichetta piccola (sopra il titolo)",
    "status": "Stato",
    "cat": "Categoria e anno",
    "note": "Nota",
    "badge": "Etichetta",
    "btn": "Testo del pulsante",
    "level": "Livello",
    "meta": "Riga di dettaglio (durata · formato)",
    "label": "Etichetta",
    "link": "Testo del link",
    "subject": "Oggetto consigliato",
    "panelTitle": "Titolo del riquadro",
    "replyLabel": "Etichetta del tempo di risposta",
    "replyValue": "Tempo di risposta",
}

NAV_LABELS = {
    "nav.home": "Home",
    "nav.projects": "Progetti",
    "nav.training": "Formazione",
    "nav.operations": "Attività operative",
    "nav.university": "Università",
    "nav.notes": "Note",
    "nav.contact": "Contatti",
}

FOOTER_LABELS = {
    "footer.about": "Testo di presentazione",
    "footer.badge": "Piccola etichetta",
    "footer.nav": "Titolo colonna «Naviga»",
    "footer.areas": "Titolo colonna «Aree»",
    "footer.contacts": "Titolo colonna «Contatti»",
    "footer.remote": "Nota sulle attività da remoto",
    "footer.copyright": "Copyright",
    "footer.built": "Nota di costruzione del sito",
}


def auto_label(key):
    tail = key.split(".")[-1]
    if tail in SUFFIX:
        return SUFFIX[tail]
    m = re.fullmatch(r"b(\d+)", tail)
    if m:
        return "Punto %s" % m.group(1)
    m = re.fullmatch(r"a(\d+)", tail)
    if m:
        return "Voce %s" % m.group(1)
    m = re.fullmatch(r"li(\d+)", tail)
    if m:
        return "Elenco — voce %s" % m.group(1)
    m = re.fullmatch(r"title(\d+)", tail)
    if m:
        return "Titolo — riga %s" % m.group(1)
    m = re.fullmatch(r"cta(\d+)", tail)
    if m:
        return "Pulsante %s" % m.group(1)
    return tail


def block(title, *fields):
    out = []
    for f in fields:
        if isinstance(f, str):
            out.append({"key": f})
        else:
            out.append(dict(f))
    return {"title": title, "fields": out}


# --------------------------------------------------------------------------
# Organizzazione del sito: pagine -> riquadri -> campi
# --------------------------------------------------------------------------

# --------------------------------------------------------------------------
# Progetti: schede presenti nel file, filtri, nuova scheda
# --------------------------------------------------------------------------

PROJECT_AREAS = [
    ("difesa", "Difesa"),
    ("offensiva", "Offensiva"),
    ("ricerca", "Ricerca"),
    ("tooling", "Tooling"),
]

PROJECT_BADGES = [
    ("badge--progress", "In corso (giallo)"),
    ("badge--done", "Completato (verde)"),
    ("badge--proto", "Prototipo (azzurro)"),
]

# valore data-filter, testo italiano del pulsante, chiave i18n, testo inglese
PROJECT_FILTERS = [
    ("all", "Tutti", "projects.filter.all", "All"),
    ("difesa", "Difesa", "projects.filter.defense", "Defense"),
    ("offensiva", "Offensiva", "projects.filter.offense", "Offensive"),
    ("ricerca", "Ricerca", "projects.filter.research", "Research"),
    ("tooling", "Tooling", "projects.filter.tooling", "Tooling"),
]

CARD_RE = re.compile(r'[ \t]*<article\b[^>]*\bclass="card"[^>]*>.*?</article>[ \t]*\n?', re.S)


def read_projects_html():
    path = ROOT / "projects.html"
    return path.read_text(encoding="utf-8") if path.exists() else ""


def project_cards(text):
    """Elenca le schede progetto trovate in projects.html, nell'ordine del file."""
    cards = []
    for m in CARD_RE.finditer(text):
        card_html = m.group(0)
        mpref = re.search(r'data-i18n="(projects\.p\d+)\.title"', card_html)
        if not mpref:
            continue
        mnum = re.search(r'class="card-num"[^>]*>\s*([^<]+?)\s*<', card_html)
        mcat = re.search(r'data-category="([^"]+)"', card_html)
        mtags = re.search(r'<ul class="tag-list">(.*?)</ul>', card_html, re.S)
        tags = []
        if mtags:
            tags = [html.unescape(t).strip() for t in re.findall(r'<li class="tag">(.*?)</li>', mtags.group(1), re.S)]
            tags = [t for t in tags if t]
        cards.append({
            "num": html.unescape(mnum.group(1)) if mnum else "",
            "category": mcat.group(1) if mcat else "",
            "prefix": mpref.group(1),
            "tags": tags,
        })
    return cards


def next_project_num(text):
    nums = [int(m.group(1)) for m in re.finditer(r'data-i18n="projects\.p(\d+)\.title"', text)]
    return (max(nums) + 1) if nums else 1


def new_project_block(next_num):
    """Riquadro per creare una scheda nuova (i campi non esistono ancora nel sito)."""
    return block(
        "Aggiungi un nuovo progetto — sarà P-%02d" % next_num,
        {"key": "new.category", "label": "Area del progetto (decide il filtro)", "kind": "select",
         "options": [{"value": v, "label": l} for v, l in PROJECT_AREAS], "it": "difesa"},
        {"key": "new.badge", "label": "Colore dello stato", "kind": "select",
         "options": [{"value": v, "label": l} for v, l in PROJECT_BADGES], "it": "badge--progress"},
        {"key": "new.status", "label": "Stato (es. In corso · Completato · Prototipo)", "it": "", "en": ""},
        {"key": "new.title", "label": "Titolo del progetto", "it": "", "en": ""},
        {"key": "new.desc", "label": "Descrizione (una o due frasi)", "it": "", "en": ""},
        {"key": "new.tags", "label": "Tag separati da virgola (es. Linux, CIS, Automation)", "kind": "tags", "it": "", "en": ""},
        {"key": "new.cat", "label": "Categoria e anno (es. Difesa · 2027)", "it": "", "en": ""},
        {"key": "new.hidewip", "label": "Nascondi il riquadro «Work in progress» (consigliato col primo progetto)", "kind": "check", "it": "1"},
    )


def projects_blocks():
    text = read_projects_html()
    cards = project_cards(text)
    blocks = [block("Intestazione della pagina", "projects.kicker", "projects.title", "projects.lead")]
    blocks.append(block("Riquadro «Work in progress»", "projects.wip.title", "projects.wip.badge", "projects.wip.text"))
    for c in cards:
        p = c["prefix"]
        blocks.append(block(
            "Scheda progetto %s" % (c["num"] or p),
            {"key": p + ".status", "label": "Stato (per esempio: Completato · In corso · Prototipo)"},
            {"key": p + ".title", "label": "Titolo del progetto"},
            {"key": p + ".desc", "label": "Descrizione"},
            {"key": p + ".cat", "label": "Categoria e anno (per esempio: Difesa · 2026)"},
            {"key": p + ".tags", "label": "Tag separati da virgola (non si traducono)", "kind": "tags"},
            {"key": p + ".delete", "label": "Rimuovi questa scheda quando premi Salva", "kind": "check"},
        ))
    blocks.append(new_project_block(next_project_num(text)))
    blocks.append(block("Filtri dell'elenco (pulsanti sopra le schede)",
                        {"key": "projects.filter.all", "label": "Tutti"},
                        {"key": "projects.filter.defense", "label": "Difesa"},
                        {"key": "projects.filter.offense", "label": "Offensiva"},
                        {"key": "projects.filter.research", "label": "Ricerca"},
                        {"key": "projects.filter.tooling", "label": "Tooling"}))
    blocks.append(block("Nota e invito finale", "projects.cta.title", "projects.cta.text", "projects.cta.btn"))
    return blocks


def training_blocks():
    blocks = [block("Intestazione della pagina", "training.kicker", "training.title", "training.lead",
                    "training.courses.kicker", "training.courses.title")]
    for i in range(1, 5):
        fields = ["level", "title", "desc", "b1", "b2", "b3", "b4", "b5", "meta"]
        blocks.append(block("Percorso T-0%d" % i, *["training.c%d.%s" % (i, f) for f in fields]))
    blocks.append(block("Metodo — intestazione", "training.method.kicker", "training.method.title"))
    for i in range(1, 5):
        blocks.append(block("Metodo — fase %d" % i, "training.m%d.title" % i, "training.m%d.desc" % i))
    blocks.append(block("Destinatari — intestazione", "training.audience.kicker", "training.audience.title"))
    for i in range(1, 4):
        blocks.append(block("Destinatario %d" % i, "training.a%d.title" % i, "training.a%d.desc" % i))
    blocks.append(block("Invito finale", "training.cta.title", "training.cta.text", "training.cta.btn"))
    return blocks


def operations_blocks():
    blocks = [
        block("Intestazione della pagina", "operations.kicker", "operations.title", "operations.lead"),
        block("Avviso in evidenza", "operations.alert.title", "operations.alert.text"),
        block("Ambiti — intestazione", "operations.cap.kicker", "operations.cap.title"),
    ]
    for i in range(1, 5):
        blocks.append(block("Ambito di attività %d" % i,
                            "operations.s%d.title" % i, "operations.s%d.desc" % i,
                            "operations.s%d.b1" % i, "operations.s%d.b2" % i, "operations.s%d.b3" % i))
    blocks.append(block("Metodo — intestazione", "operations.method.kicker", "operations.method.title"))
    for i in range(1, 6):
        blocks.append(block("Metodo — fase %d" % i, "operations.t%d.title" % i, "operations.t%d.desc" % i))
    blocks.append(block("Regole di ingaggio — intestazione", "operations.roe.kicker", "operations.roe.title", "operations.roe.lead"))
    for i in range(1, 6):
        blocks.append(block("Regola %d" % i, "operations.roe%d.title" % i, "operations.roe%d.desc" % i))
    blocks.append(block("Invito finale", "operations.cta.title", "operations.cta.text", "operations.cta.btn"))
    return blocks


def university_blocks():
    blocks = [
        block("Intestazione della pagina", "university.kicker", "university.title", "university.lead"),
        block("Proposte — intestazione", "university.offer.kicker", "university.offer.title"),
    ]
    for i in range(1, 5):
        blocks.append(block("Proposta %d" % i, "university.u%d.title" % i, "university.u%d.desc" % i))
    blocks.append(block("Collaborazioni — intestazione", "university.collab.kicker", "university.collab.title",
                        "university.collab.panelTitle", "university.collab.badge"))
    for i in range(1, 4):
        blocks.append(block("Collaborazioni — riga %d" % i,
                            {"key": "university.collab.r%da" % i, "label": "Ateneo o ente"},
                            {"key": "university.collab.r%db" % i, "label": "Attività"},
                            {"key": "university.collab.r%dc" % i, "label": "Anno"}))
    blocks.append(block("Collaborazioni — nota", "university.collab.note"))
    blocks.append(block("A chi si rivolge — intestazione", "university.audience.kicker", "university.audience.title"))
    for i in range(1, 3):
        blocks.append(block("Sezione %d" % i, "university.aud%d.label" % i, "university.aud%d.title" % i,
                            "university.aud%d.text" % i, "university.aud%d.link" % i))
    blocks.append(block("Invito finale", "university.cta.title", "university.cta.text", "university.cta.btn"))
    return blocks


def notes_blocks():
    blocks = [
        block("Intestazione della pagina", "notes.kicker", "notes.title", "notes.lead"),
        block("Nota 01 — intestazione", "notes.a1.kicker", "notes.a1.title", "notes.a1.lead"),
        block("Nota 01 — paragrafi",
              *[{"key": "notes.a1.p%d" % i, "label": "Paragrafo %d" % i} for i in range(1, 9)]),
    ]
    facts = []
    for i in range(1, 6):
        facts.append({"key": "notes.facts.f%d.t" % i, "label": "Voce %d — etichetta" % i})
        facts.append({"key": "notes.facts.f%d.v" % i, "label": "Voce %d — valore" % i})
    blocks.append(block("Nota 01 — scheda riassuntiva", "notes.facts.title", *facts))
    blocks.append(block("Nota 01 — riga di chiusura", "notes.a1.meta"))
    return blocks


def contact_blocks():
    blocks = [
        block("Intestazione della pagina", "contact.kicker", "contact.title", "contact.lead"),
        block("Contatto diretto", "contact.main.kicker", "contact.main.title", "contact.main.text", "contact.main.note"),
        block("Canali", "contact.channels.title", "contact.channels.replyLabel", "contact.channels.replyValue"),
        block("Cosa scrivere — intestazione", "contact.write.kicker", "contact.write.title"),
    ]
    for i in range(1, 4):
        blocks.append(block("Voce %d" % i, "contact.w%d.title" % i, "contact.w%d.desc" % i))
    blocks.append(block("Segnalazioni — intestazione", "contact.disclosure.kicker", "contact.disclosure.title",
                        "contact.disclosure.subject", "contact.disclosure.text"))
    return blocks


def home_extra_blocks():
    blocks = [
        block("Apertura (hero)",
              {"key": "home.kicker", "label": "Etichetta piccola"},
              {"key": "home.title1", "label": "Titolo grande — riga 1"},
              {"key": "home.title2", "label": "Titolo grande — riga 2"},
              {"key": "home.lead", "label": "Frase di introduzione"},
              {"key": "home.cta1", "label": "Pulsante 1"},
              {"key": "home.cta2", "label": "Pulsante 2"}),
        block("Radar — etichette", "home.radar.label", "home.radar.status"),
        block("Sezione Profilo — intestazione", "home.profile.kicker", "home.profile.title"),
        block("Sezione Aree — intestazione", "home.areas.kicker", "home.areas.title", "home.areas.lead"),
        block("Sezione Aree — elenco",
              {"key": "home.areas.a1", "label": "Area 1"},
              {"key": "home.areas.a2", "label": "Area 2"},
              {"key": "home.areas.a3", "label": "Area 3"},
              {"key": "home.areas.a4", "label": "Area 4"},
              {"key": "home.areas.link", "label": "Testo del link «tutte le aree»"}),
        block("Sezione Progetti in evidenza — intestazione", "home.work.kicker", "home.work.title", "home.work.link"),
        block("Sezione Percorsi — intestazione", "home.paths.kicker", "home.paths.title"),
        block("Scheda Formazione", "home.training.panel.label", "home.training.panel.title", "home.training.panel.text",
              "home.training.panel.li1", "home.training.panel.li2", "home.training.panel.li3", "home.training.panel.link"),
        block("Scheda Università", "home.university.panel.label", "home.university.panel.title", "home.university.panel.text",
              "home.university.panel.li1", "home.university.panel.li2", "home.university.panel.li3", "home.university.panel.link"),
        block("Invito finale", "home.cta.kicker", "home.cta.title", "home.cta.text", "home.cta.btn"),
    ]
    return blocks


def common_blocks():
    blocks = [block("Menu di navigazione", *[{"key": k, "label": v} for k, v in NAV_LABELS.items()])]
    blocks.append(block("Piè di pagina", *[{"key": k, "label": v} for k, v in FOOTER_LABELS.items()]))
    blocks.append(block("Etichette generali",
                        {"key": "utility.tag", "label": "Etichetta in alto a sinistra (motto)"},
                        {"key": "a11y.skip", "label": "Link «Vai al contenuto» (accessibilità)"}))
    blocks.append(block("Frase scorrevole in alto (ticker)",
                        *[{"key": "ticker.%d" % i, "label": "Frase %d" % i} for i in range(1, 15)]))
    blocks.append(block("Titoli delle linguette del browser (in alto nella finestra)",
                        {"key": "meta.home.title", "label": "Home"},
                        {"key": "meta.projects.title", "label": "Progetti"},
                        {"key": "meta.training.title", "label": "Formazione"},
                        {"key": "meta.operations.title", "label": "Attività operative"},
                        {"key": "meta.university.title", "label": "Università"},
                        {"key": "meta.notes.title", "label": "Note"},
                        {"key": "meta.contact.title", "label": "Contatti"}))
    return blocks


CURATED = [
    {"id": "profilo", "label": "Profilo", "blocks": [
        block("Finestra S-01 — Percorso di studi",
              {"key": "home.slots.s1.title", "label": "Titolo della finestra"},
              {"key": "home.slots.s1.body", "label": "Testo mostrato nella finestra", "kind": "slot"}),
        block("Finestra S-02 — Certificazioni",
              {"key": "home.slots.s2.title", "label": "Titolo della finestra"},
              {"key": "home.slots.s2.body", "label": "Testo mostrato nella finestra", "kind": "slot"}),
        block("Finestra S-03 — Aree di specializzazione",
              {"key": "home.slots.s3.title", "label": "Titolo della finestra"},
              {"key": "home.slots.s3.body", "label": "Testo mostrato nella finestra", "kind": "slot"}),
        block("Finestre vuote — testo segnaposto (uguale per tutte)",
              {"key": "home.slots.empty", "label": "Testo mostrato finché una finestra è vuota"}),
    ]},
    {"id": "progetti", "label": "Progetti", "blocks": None},  # letto al momento: le schede crescono
    {"id": "formazione", "label": "Formazione", "blocks": training_blocks()},
    {"id": "operazioni", "label": "Attività operative", "blocks": operations_blocks()},
    {"id": "universita", "label": "Università", "blocks": university_blocks()},
    {"id": "note", "label": "Note", "blocks": notes_blocks()},
    {"id": "contatti", "label": "Contatti", "blocks": contact_blocks()},
    {"id": "home", "label": "Home — altri testi", "blocks": home_extra_blocks()},
    {"id": "comune", "label": "Menu e piè di pagina", "blocks": common_blocks()},
]


# --------------------------------------------------------------------------
# Lettura / scrittura dei file del sito
# --------------------------------------------------------------------------

def elem_re(key):
    return re.compile(
        r'<([a-zA-Z][\w-]*)(?=[^>]*\sdata-i18n="' + re.escape(key) + r'")[^>]*>(.*?)</\1>',
        re.S,
    )


def get_inner(text, key):
    m = elem_re(key).search(text)
    return m.group(2) if m else None


def replace_inner(text, key, value_html):
    return elem_re(key).subn(lambda m: m.group(0)[:m.start(2) - m.start(0)] + value_html + m.group(0)[m.end(2) - m.start(0):], text)


def read_en():
    out = {}
    text = I18N.read_text(encoding="utf-8")
    for line in text.splitlines():
        m = re.match(r'^\s*"([^"\n]+)":\s*"(.*)",?\s*$', line)
        if not m:
            continue
        raw = m.group(2)
        try:
            val = json.loads('"' + raw + '"')
        except Exception:
            val = raw
        out[m.group(1)] = val
    return out


def escape_js(value):
    return value.replace("\\", "\\\\").replace('"', '\\"')


def set_en(text, key, value):
    line_re = re.compile(r'^([ \t]*)"' + re.escape(key) + r'":\s*".*",?[ \t]*$', re.M)
    if line_re.search(text):
        def repl(m):
            return m.group(1) + '"' + key + '": "' + escape_js(value) + '",'
        return line_re.sub(repl, text, count=1), True

    # Chiave nuova: si aggiunge in fondo alla sezione con lo stesso prefisso
    # (per esempio "projects.p7.title" dopo l'ultima voce "projects.*").
    prefix = key.split(".")[0]
    anchor = re.compile(r'^([ \t]*)"' + re.escape(prefix) + r'\.[^"\n]*":\s*".*",?[ \t]*$', re.M)
    found = None
    for found in anchor.finditer(text):
        pass
    if found is not None:
        indent = found.group(1)
        head = text[:found.end()]
        if not head.rstrip().endswith(","):
            head += ","
        new_line = '"' + key + '": "' + escape_js(value) + '",'
        return head + "\n" + indent + new_line + text[found.end():], True

    anchor = re.compile(r'^([ \t]*)"home\.slots\.s3\.title":\s*".*",?[ \t]*$', re.M)
    m = anchor.search(text)
    if m:
        indent = m.group(1)
        new_line = '"' + key + '": "' + escape_js(value) + '",'
        return text[:m.end()] + "\n" + indent + new_line + text[m.end():], True
    return text, False


def clean_for_html(text):
    """Da testo scritto nel modulo a HTML sicuro: niente tag, a capo -> <br>."""
    text = (text or "").replace("\r\n", "\n").replace("\r", "\n").strip()
    text = html.escape(text, quote=False)
    return text.replace("\n", "<br>")


def slot_re(sid):
    return re.compile(
        r'(<button[^>]*data-slot="' + re.escape(sid) + r'".*?<span class="slot-body">).*?(</span>\s*</button>)',
        re.S,
    )


def get_slot_body(index_text, sid):
    key = "home.slots.%s.body" % sid
    inner = get_inner(index_text, key)
    return inner if inner is not None else ""


def to_display(raw):
    """Dal sorgente HTML al testo semplice da mostrare nel modulo."""
    if raw is None:
        return ""
    text = re.sub(r"<br\s*/?>", "\n", raw, flags=re.I)
    return html.unescape(text)


def build_data():
    en = read_en()
    html_texts = {p: (ROOT / p).read_text(encoding="utf-8") for p in PAGES}
    index_text = html_texts["index.html"]
    covered = set()
    pages_out = []

    cards = project_cards(html_texts["projects.html"])

    for spec in CURATED:
        blocks_out = []
        spec_blocks = spec["blocks"] if spec["blocks"] is not None else projects_blocks()
        for b in spec_blocks:
            fields_out = []
            for f in b["fields"]:
                key = f["key"]
                kind = f.get("kind", "text")
                label = f.get("label") or auto_label(key)

                # Riquadro «Aggiungi un nuovo progetto»: campi che non esistono
                # ancora nel sito, quindi si mostrano sempre con i valori iniziali.
                if key.startswith("new."):
                    out = {"key": key, "label": label, "kind": kind,
                           "it": f.get("it", ""), "en": f.get("en", "")}
                    if f.get("options"):
                        out["options"] = f["options"]
                    fields_out.append(out)
                    continue

                # Tag di una scheda progetto: stanno in <ul class="tag-list">,
                # non hanno una chiave di traduzione.
                if kind == "tags":
                    prefix = key.rsplit(".", 1)[0]
                    card = next((c for c in cards if c["prefix"] == prefix), None)
                    if card is None:
                        continue
                    fields_out.append({"key": key, "label": label, "kind": "tags",
                                       "it": ", ".join(card["tags"]), "en": ""})
                    continue

                # Casella «Rimuovi questa scheda»: non ha testo, si spunta soltanto.
                if kind == "check":
                    fields_out.append({"key": key, "label": label, "kind": "check", "it": "", "en": ""})
                    continue

                if kind == "slot":
                    sid = key.split(".")[2]
                    it_raw = get_slot_body(index_text, sid)
                else:
                    it_raw = None
                    for p in PAGES:
                        it_raw = get_inner(html_texts[p], key)
                        if it_raw is not None:
                            break
                    if it_raw is None:
                        continue
                covered.add(key)
                fields_out.append({
                    "key": key,
                    "label": label,
                    "kind": kind,
                    "it": to_display(it_raw),
                    "en": to_display(en.get(key, "")),
                })
            if fields_out:
                blocks_out.append({"title": b["title"], "fields": fields_out})
        pages_out.append({"id": spec["id"], "label": spec["label"], "blocks": blocks_out})

    # Eventuali testi non ancora organizzati (rete di sicurezza per il futuro)
    leftovers = []
    for p in PAGES:
        for k in re.findall(r'data-i18n="([^"]+)"', html_texts[p]):
            if k not in covered and k not in ("home.slots.empty",):
                if k not in [lf["key"] for lf in leftovers]:
                    leftovers.append({"key": k, "label": k, "kind": "text",
                                      "it": to_display(get_inner(html_texts[p], k) or ""),
                                      "en": to_display(en.get(k, ""))})
    if leftovers:
        pages_out.append({"id": "altro", "label": "Altri testi", "blocks": [{"title": "Testi non ancora organizzati", "fields": leftovers}]})

    cfg_text = CONFIG.read_text(encoding="utf-8")
    settings = {}
    for name in ("email", "github", "linkedin"):
        m = re.search(r'^\s*' + name + r':\s*"([^"]*)"', cfg_text, re.M)
        settings[name] = m.group(1) if m else ""

    return {"pages": pages_out, "settings": settings}


def apply_settings(cfg_text, settings):
    for name in ("email", "github", "linkedin"):
        if name not in settings:
            continue
        value = str(settings[name]).replace("\\", "\\\\").replace('"', '\\"').strip()

        def repl(m):
            return m.group(1) + value + m.group(2)

        cfg_text, n = re.subn(r'(^\s*' + name + r':\s*")[^"]*(")', repl, cfg_text, count=1, flags=re.M)
    return cfg_text


# --------------------------------------------------------------------------
# Scrittura delle schede progetto (nuove, tag, rimozione)
# --------------------------------------------------------------------------

def div_end(text, start):
    """Dato l'indice di un '<div', restituisce l'indice subito dopo il '</div>' che lo chiude."""
    pos = text.find(">", start) + 1
    depth = 1
    tag_re = re.compile(r"<div\b|</div\s*>", re.I)
    while pos < len(text):
        m = tag_re.search(text, pos)
        if not m:
            return len(text)
        if m.group(0).lower().startswith("</"):
            depth -= 1
            if depth == 0:
                return m.end()
        else:
            depth += 1
        pos = m.end()
    return len(text)


def find_div(text, cls):
    """Trova il primo <div class="... cls ...">. Restituisce (inizio, fine) oppure None."""
    pat = re.compile(r'<div\b[^>]*\bclass="[^"]*(?<![\w-])' + re.escape(cls) + r'(?![\w-])[^"]*"[^>]*>')
    m = pat.search(text)
    if not m:
        return None
    return m.start(), div_end(text, m.start())


def cut_range(text, start, end):
    """Toglie text[start:end] estendendo ai margini della riga (e al ritorno a capo)."""
    ls = text.rfind("\n", 0, start) + 1
    if text[ls:start].strip() == "":
        start = ls
    nl = text.find("\n", end)
    if nl != -1 and text[end:nl].strip() == "":
        end = nl + 1
    return text[:start] + text[end:]


def build_card_html(num, category, badge, prefix, status_it, title_it, desc_it, cat_it, tags):
    items = "".join('<li class="tag">%s</li>' % html.escape(t, quote=False) for t in tags)
    lines = [
        '          <article class="card" data-category="%s" data-reveal>' % category,
        '            <div class="card-top">',
        '              <span class="card-num">%s</span>' % num,
        '              <span class="badge %s" data-i18n="%s.status">%s</span>' % (badge, prefix, status_it),
        '            </div>',
        '            <h2 class="card-title" data-i18n="%s.title">%s</h2>' % (prefix, title_it),
        '            <p class="card-text" data-i18n="%s.desc">%s</p>' % (prefix, desc_it),
        '            <ul class="tag-list">',
        '              %s' % items,
        '            </ul>',
        '            <p class="card-meta" data-i18n="%s.cat">%s</p>' % (prefix, cat_it),
        '          </article>',
    ]
    return "\n".join(lines) + "\n"


def build_filters_html():
    lines = ['        <div class="filters" role="group" aria-label="Filtra per area" data-i18n-attr="aria-label:projects.filters.label" data-reveal>']
    for value, it_label, key, _en in PROJECT_FILTERS:
        pressed = "true" if value == "all" else "false"
        lines.append('          <button type="button" class="filter" data-filter="%s" aria-pressed="%s" data-i18n="%s">%s</button>' % (value, pressed, key, it_label))
    lines.append('        </div>')
    return "\n".join(lines) + "\n"


def ensure_grid(text):
    """Assicura barra filtri + <div class="grid-3">. Restituisce (testo, creato)."""
    if find_div(text, "grid-3"):
        return text, False
    block = build_filters_html() + "\n" + '        <div class="grid-3">\n        </div>\n\n'
    m = re.search(r'^[ \t]*<div class="cta-band', text, re.M)
    if m:
        return text[:m.start()] + block + text[m.start():], True
    idx = text.find("</main>")
    if idx != -1:
        return text[:idx] + block + text[idx:], True
    return text + block, True


def add_card_to_grid(text, card_html):
    loc = find_div(text, "grid-3")
    if not loc:
        return text, False
    start, end = loc
    close = text.rfind("</div>", start, end)
    if close == -1:
        return text, False
    ls = text.rfind("\n", 0, close) + 1
    if text[ls:close].strip() == "":
        insert_at = ls
        sep = "" if text[:insert_at].endswith("\n\n") else "\n"
    else:
        insert_at = close
        sep = "\n"
    return text[:insert_at] + sep + card_html + text[insert_at:], True


def replace_card_tags(text, prefix, tags):
    items = "".join('<li class="tag">%s</li>' % html.escape(t, quote=False) for t in tags)
    for m in CARD_RE.finditer(text):
        card_html = m.group(0)
        if ('data-i18n="' + prefix + '.title"') not in card_html:
            continue
        mt = re.search(r'<ul class="tag-list">(.*?)</ul>', card_html, re.S)
        if not mt:
            return text, False
        inner = ("\n              " + items + "\n            ") if items else "\n            "
        new_block = card_html[:mt.start(1)] + inner + card_html[mt.end(1):]
        return text[:m.start()] + new_block + text[m.end():], True
    return text, False


def remove_card(text, prefix):
    for m in CARD_RE.finditer(text):
        if ('data-i18n="' + prefix + '.title"') in m.group(0):
            return cut_range(text, m.start(), m.end()), True
    return text, False


def remove_en_prefix(text, prefix):
    return re.sub(r'^[ \t]*"' + re.escape(prefix) + r'\.[^"\n]*":\s*".*",?[ \t]*\n?', "", text, flags=re.M)


def trim_empty_projects(text):
    """Se non restano schede, toglie barra filtri e griglia vuota."""
    if project_cards(text):
        return text
    for cls in ("filters", "grid-3"):
        loc = find_div(text, cls)
        if loc:
            text = cut_range(text, loc[0], loc[1])
    return re.sub(r"\n{3,}", "\n\n", text)


def remove_wip_panel(text):
    loc = find_div(text, "collab-panel")
    if not loc:
        return text
    return cut_range(text, loc[0], loc[1])


def create_project(np, html_text, en_text):
    """Crea una scheda progetto nuova (HTML + voci inglesi)."""
    def val(name, lang):
        return str((np.get("new." + name) or {}).get(lang, "") or "").strip()

    title_it, title_en = val("title", "it"), val("title", "en")
    desc_it, desc_en = val("desc", "it"), val("desc", "en")
    status_it, status_en = val("status", "it"), val("status", "en")
    cat_it, cat_en = val("cat", "it"), val("cat", "en")
    tags_raw = val("tags", "it")
    category = str((np.get("new.category") or {}).get("it", "") or "").strip()
    badge = str((np.get("new.badge") or {}).get("it", "") or "").strip()
    hidewip = str((np.get("new.hidewip") or {}).get("it", "")).strip() in ("1", "true", "on", "si", "sì")

    if not any([title_it, title_en, desc_it, desc_en, status_it, status_en, cat_it, cat_en, tags_raw]):
        return {"errors": []}

    errors = []
    checks = [
        ("Titolo", "it", title_it), ("Titolo", "en", title_en),
        ("Descrizione", "it", desc_it), ("Descrizione", "en", desc_en),
        ("Stato", "it", status_it), ("Stato", "en", status_en),
        ("Categoria e anno", "it", cat_it), ("Categoria e anno", "en", cat_en),
    ]
    for name, lang, value in checks:
        if not value:
            errors.append("Nuovo progetto: manca «%s» in %s" % (name, "italiano" if lang == "it" else "inglese"))
    if category not in dict(PROJECT_AREAS):
        errors.append("Nuovo progetto: area non valida (%s)" % (category or "vuota"))
    if badge not in dict(PROJECT_BADGES):
        badge = "badge--progress"
    if errors:
        return {"errors": errors}

    nums = [int(m.group(1)) for m in re.finditer(r'data-i18n="projects\.p(\d+)\.title"', html_text)]
    n = (max(nums) + 1) if nums else 1
    prefix = "projects.p%d" % n
    while ('"' + prefix + ".") in en_text:
        n += 1
        prefix = "projects.p%d" % n
    num = "P-%02d" % n

    tags = [t.strip() for t in re.split(r"[,;\n]", tags_raw) if t.strip()]
    card_html = build_card_html(num, category, badge, prefix,
                                clean_for_html(status_it), clean_for_html(title_it),
                                clean_for_html(desc_it), clean_for_html(cat_it), tags)

    html_text, grid_created = ensure_grid(html_text)
    html_text, ok = add_card_to_grid(html_text, card_html)
    if not ok:
        return {"errors": ["Nuovo progetto: non trovo la griglia delle schede in projects.html"]}

    if hidewip:
        html_text = remove_wip_panel(html_text)
    html_text = re.sub(r"\n{3,}", "\n\n", html_text)

    if grid_created:
        for _v, _it, key, en_label in PROJECT_FILTERS:
            en_text, _ = set_en(en_text, key, en_label)
        en_text, _ = set_en(en_text, "projects.filters.label", "Filter by area")

    en_text, _ = set_en(en_text, prefix + ".status", clean_for_html(status_en))
    en_text, _ = set_en(en_text, prefix + ".title", clean_for_html(title_en))
    en_text, _ = set_en(en_text, prefix + ".cat", clean_for_html(cat_en))
    en_text, _ = set_en(en_text, prefix + ".desc", clean_for_html(desc_en))

    return {"errors": [], "created": True, "html": html_text, "en": en_text, "num": num}


def save_all(payload):
    updates = payload.get("updates") or []
    settings = payload.get("settings") or {}
    newproj = payload.get("newproject") or {}
    errors = []
    saved = 0
    created = 0
    deleted = 0
    created_num = ""
    deletions = []

    html_texts = {p: (ROOT / p).read_text(encoding="utf-8") for p in PAGES}
    en_text = I18N.read_text(encoding="utf-8")
    en_map = read_en()
    touched_html = set()
    touched_en = False

    for u in updates:
        key = u.get("key", "")
        kind = u.get("kind", "text")
        it_value = u.get("it", "")
        en_value = u.get("en", "")

        # Casella «Rimuovi questa scheda»: l'eliminazione vera avviene dopo,
        # così le modifiche agli altri testi si applicano prima.
        if kind == "check":
            if key.endswith(".delete") and str(it_value).strip() in ("1", "true", "on", "si", "sì"):
                deletions.append(key[:-7])
            continue

        # Tag di una scheda: vivono dentro <ul class="tag-list">, non in i18n.
        if kind == "tags":
            prefix = key.rsplit(".", 1)[0]
            tags = [t.strip() for t in re.split(r"[,;\n]", str(it_value)) if t.strip()]
            new_html, ok = replace_card_tags(html_texts["projects.html"], prefix, tags)
            if not ok:
                errors.append("Scheda non trovata per i tag: " + key)
                continue
            html_texts["projects.html"] = new_html
            touched_html.add("projects.html")
            saved += 1
            continue

        if kind == "slot":
            m = re.fullmatch(r"home\.slots\.(s\d)\.body", key)
            if not m:
                errors.append("Chiave finestra non valida: " + key)
                continue
            sid = m.group(1)
            if it_value.strip():
                it_html = clean_for_html(it_value)
                inner = '<span class="slot-text" data-i18n="' + key + '">' + it_html + "</span>"
                new_text, n = slot_re(sid).subn(lambda mm, inner=inner: mm.group(1) + inner + mm.group(2),
                                                html_texts["index.html"], count=1)
                if not n:
                    errors.append("Finestra %s non trovata in index.html" % sid)
                    continue
                html_texts["index.html"] = new_text
                touched_html.add("index.html")
        else:
            it_html = clean_for_html(it_value)
            found = False
            for p in PAGES:
                new_text, n = replace_inner(html_texts[p], key, it_html)
                if n:
                    html_texts[p] = new_text
                    touched_html.add(p)
                    found = True
            if not found and key not in en_map:
                errors.append("Testo non trovato nelle pagine: " + key)
                continue
            # Se la chiave non compare piu' nelle pagine ma esiste nel dizionario
            # (per esempio il segnaposto home.slots.empty quando tutte le finestre
            # sono piene), si aggiorna solo la traduzione inglese.

        if en_map.get(key, "") != en_value or key not in en_map:
            new_en, ok = set_en(en_text, key, clean_for_html(en_value) if en_value.strip() else "")
            if ok:
                en_text = new_en
                touched_en = True
            else:
                errors.append("Non riesco ad aggiornare l'inglese di: " + key)
        saved += 1

    # Eliminazioni delle schede spuntate con «Rimuovi questa scheda»
    for prefix in deletions:
        new_html, ok = remove_card(html_texts["projects.html"], prefix)
        if not ok:
            errors.append("Scheda non trovata da rimuovere: " + prefix)
            continue
        html_texts["projects.html"] = new_html
        touched_html.add("projects.html")
        en_text = remove_en_prefix(en_text, prefix)
        touched_en = True
        deleted += 1
    if deleted:
        html_texts["projects.html"] = trim_empty_projects(html_texts["projects.html"])

    # Nuovo progetto compilato nel riquadro «Aggiungi un nuovo progetto»
    if newproj:
        res_new = create_project(newproj, html_texts["projects.html"], en_text)
        errors.extend(res_new.get("errors") or [])
        if res_new.get("created"):
            html_texts["projects.html"] = res_new["html"]
            en_text = res_new["en"]
            touched_html.add("projects.html")
            touched_en = True
            created = 1
            created_num = res_new.get("num", "")

    # Se qualcosa non e' andato, non si scrive nulla: il sito resta com'era.
    if errors:
        return {"ok": False, "saved": 0, "errors": errors}

    if touched_en:
        I18N.write_text(en_text, encoding="utf-8")
    for p in touched_html:
        (ROOT / p).write_text(html_texts[p], encoding="utf-8")

    if settings:
        cfg_text = CONFIG.read_text(encoding="utf-8")
        cfg_text = apply_settings(cfg_text, settings)
        CONFIG.write_text(cfg_text, encoding="utf-8")

    return {"ok": True, "saved": saved, "errors": [], "created": created,
            "deleted": deleted, "num": created_num}


# --------------------------------------------------------------------------
# Interfaccia web (pagina dell'editor)
# --------------------------------------------------------------------------

UI_HTML = r"""<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CASPA — Editor dei testi</title>
<style>
  :root { --bg:#070c12; --panel:#0d151f; --panel2:#111b27; --line:rgba(148,178,208,.18);
          --ink:#e8eef5; --dim:#9fb0c2; --muted:#748699; --gold:#d8a63a; --gold-b:#f1c96a; --green:#6fbf8f; }
  * { box-sizing: border-box; }
  html, body { margin:0; padding:0; }
  body { background:var(--bg); color:var(--ink); font:15px/1.5 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
         padding-bottom: 86px; }
  .top { display:flex; align-items:center; justify-content:space-between; gap:16px; padding:14px 22px;
         border-bottom:1px solid var(--line); background:#081019; position:sticky; top:0; z-index:5; }
  .brand { display:flex; align-items:center; gap:10px; font-size:15px; letter-spacing:.02em; }
  .brand b { color:var(--gold-b); font-weight:650; }
  .dot { width:10px; height:10px; border-radius:50%; background:var(--gold); box-shadow:0 0 0 4px rgba(216,166,58,.15); }
  .site-link { color:var(--gold-b); text-decoration:none; border:1px solid rgba(216,166,58,.4); padding:7px 12px; border-radius:6px; font-size:13px; }
  .site-link:hover { background:rgba(216,166,58,.1); }
  .tabs { display:flex; gap:6px; overflow-x:auto; padding:12px 22px 0; border-bottom:1px solid var(--line); background:#081019; position:sticky; top:53px; z-index:4; }
  .tab { flex:none; background:transparent; color:var(--dim); border:1px solid transparent; border-bottom:none;
         padding:9px 14px; border-radius:8px 8px 0 0; cursor:pointer; font:inherit; font-size:14px; }
  .tab:hover { color:var(--ink); }
  .tab.active { color:var(--gold-b); background:var(--panel); border-color:var(--line); }
  .wrap { max-width:1080px; margin:0 auto; padding:20px 22px 30px; }
  .toolbar { display:flex; gap:14px; align-items:center; margin-bottom:18px; flex-wrap:wrap; }
  #search { flex:1 1 280px; background:var(--panel); border:1px solid var(--line); color:var(--ink);
            padding:10px 14px; border-radius:8px; font:inherit; }
  #search:focus { outline:2px solid rgba(216,166,58,.6); border-color:transparent; }
  .hint { color:var(--muted); font-size:13px; }
  .block { background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:16px 18px; margin-bottom:16px; }
  .block h2 { margin:0 0 12px; font-size:15px; font-weight:650; color:var(--gold-b); letter-spacing:.02em; }
  .field { margin-bottom:14px; }
  .field:last-child { margin-bottom:0; }
  .flabel { display:block; color:var(--dim); font-size:13px; margin-bottom:5px; }
  .row2 { display:grid; grid-template-columns:1fr 1fr; gap:10px; }
  .cell { position:relative; }
  .lang { position:absolute; top:5px; right:7px; font-size:10px; letter-spacing:.08em; color:var(--muted);
          text-transform:uppercase; pointer-events:none; }
  textarea { width:100%; resize:none; min-height:38px; background:var(--panel2); color:var(--ink);
             border:1px solid var(--line); border-radius:7px; padding:8px 10px; font:inherit; font-size:14px; line-height:1.45; overflow:hidden; }
  textarea:focus { outline:2px solid rgba(216,166,58,.55); border-color:transparent; }
  select.pick { width:100%; background:var(--panel2); color:var(--ink); border:1px solid var(--line);
                border-radius:7px; padding:8px 10px; font:inherit; font-size:14px; }
  select.pick:focus { outline:2px solid rgba(216,166,58,.55); border-color:transparent; }
  input[type="checkbox"] { width:18px; height:18px; accent-color:var(--gold); cursor:pointer; }
  .field.changed .flabel { color:var(--gold-b); }
  .field.changed .flabel::after { content:" · modificato"; color:var(--gold); }
  .bar { position:fixed; left:0; right:0; bottom:0; display:flex; align-items:center; justify-content:space-between; gap:16px;
         padding:12px 22px; background:#081019; border-top:1px solid var(--line); z-index:6; }
  .status { color:var(--dim); font-size:14px; }
  .status.ok { color:var(--green); }
  .status.err { color:#e48a8a; }
  .save { background:var(--gold); color:#0a0e12; border:none; border-radius:8px; padding:11px 20px; font:inherit;
          font-weight:650; cursor:pointer; }
  .save:hover { background:var(--gold-b); }
  .save:disabled { opacity:.45; cursor:default; }
  @media (max-width: 760px) {
    .row2 { grid-template-columns:1fr; }
    .tabs { top:auto; position:static; }
    .top { position:static; }
  }
</style>
</head>
<body>
<header class="top">
  <div class="brand"><span class="dot"></span><span>CASPA · <b>Editor dei testi</b></span></div>
  <a class="site-link" href="/index.html" target="_blank" rel="noopener">Apri il sito ↗</a>
</header>
<nav class="tabs" id="tabs" aria-label="Sezioni del sito"></nav>
<div class="wrap">
  <div class="toolbar">
    <input id="search" type="search" placeholder="Cerca un testo da modificare (per esempio: progetto, email, titolo)…">
    <span class="hint">Italiano a sinistra, English a destra. Poi premi «Salva modifiche».</span>
  </div>
  <main id="content"></main>
</div>
<footer class="bar">
  <div id="status" class="status">Caricamento…</div>
  <button id="save" class="save" type="button" disabled>Salva modifiche</button>
</footer>
<script>
"use strict";
var state = { data: null, pageId: null, base: {}, settingsBase: {} };
var SETTING_LABELS = {
  email: "Email mostrata nel sito",
  github: "Indirizzo GitHub (es. https://github.com/tuonome)",
  linkedin: "Indirizzo LinkedIn (es. https://www.linkedin.com/in/tuonome)"
};

function fetchData() {
  return fetch("/api/data").then(function (r) { return r.json(); });
}

function baseId(key) { return "k:" + key; }
function settingId(name) { return "s:" + name; }

function rememberBase() {
  state.base = {};
  state.data.pages.forEach(function (pg) {
    pg.blocks.forEach(function (b) {
      b.fields.forEach(function (f) {
        state.base[baseId(f.key)] = { it: f.it, en: f.en };
      });
    });
  });
  state.settingsBase = {};
  Object.keys(state.data.settings).forEach(function (k) { state.settingsBase[k] = state.data.settings[k]; });
}

function isChanged(f) {
  var b = state.base[baseId(f.key)];
  return !b || b.it !== f.it || b.en !== f.en;
}

function changedCount() {
  var n = 0;
  state.data.pages.forEach(function (pg) {
    pg.blocks.forEach(function (b) { b.fields.forEach(function (f) { if (isChanged(f)) n++; }); });
  });
  Object.keys(state.data.settings).forEach(function (k) {
    if (state.data.settings[k] !== state.settingsBase[k]) n++;
  });
  return n;
}

function refreshBar() {
  var n = changedCount();
  var btn = document.getElementById("save");
  btn.disabled = n === 0;
  btn.textContent = n ? "Salva modifiche (" + n + ")" : "Salva modifiche";
  var st = document.getElementById("status");
  if (!st.dataset.lock) {
    st.textContent = n ? (n === 1 ? "1 testo modificato, non ancora salvato" : n + " testi modificati, non ancora salvati")
                       : "Nessuna modifica da salvare";
    st.className = "status";
  }
}

function grow(ta) {
  ta.style.height = "auto";
  ta.style.height = Math.min(ta.scrollHeight + 2, 420) + "px";
}

function makeArea(field, lang) {
  var ta = document.createElement("textarea");
  ta.rows = 1;
  ta.value = field[lang];
  ta.placeholder = lang === "it" ? "Testo italiano" : "English text";
  ta.spellcheck = false;
  ta.dataset.key = field.key;
  ta.dataset.lang = lang;
  ta.setAttribute("aria-label", field.label + " — " + (lang === "it" ? "italiano" : "inglese"));
  ta.addEventListener("input", function () {
    field[lang] = ta.value;
    var box = ta.closest(".field");
    if (box) box.classList.toggle("changed", isChanged(field));
    clearStatus();
    refreshBar();
    grow(ta);
  });
  return ta;
}

function clearStatus() {
  var st = document.getElementById("status");
  if (st.dataset.lock) {
    delete st.dataset.lock;
    st.className = "status";
    refreshBar();
  }
}

function renderField(field) {
  var wrap = document.createElement("div");
  wrap.className = "field" + (isChanged(field) ? " changed" : "");
  wrap.dataset.search = (field.label + " " + field.it + " " + field.en + " " + field.key).toLowerCase();

  var lab = document.createElement("label");
  lab.className = "flabel";
  lab.textContent = field.label;
  wrap.appendChild(lab);

  if (field.kind === "select") {
    var sel = document.createElement("select");
    sel.className = "pick";
    (field.options || []).forEach(function (o) {
      var opt = document.createElement("option");
      opt.value = o.value;
      opt.textContent = o.label;
      if (o.value === field.it) opt.selected = true;
      sel.appendChild(opt);
    });
    sel.addEventListener("change", function () {
      field.it = sel.value;
      wrap.classList.toggle("changed", isChanged(field));
      clearStatus();
      refreshBar();
    });
    wrap.appendChild(sel);
    return wrap;
  }

  if (field.kind === "check") {
    var box = document.createElement("input");
    box.type = "checkbox";
    box.checked = field.it === "1";
    box.setAttribute("aria-label", field.label);
    box.addEventListener("change", function () {
      field.it = box.checked ? "1" : "";
      wrap.classList.toggle("changed", isChanged(field));
      clearStatus();
      refreshBar();
    });
    wrap.appendChild(box);
    return wrap;
  }

  if (field.kind === "tags") {
    var taT = document.createElement("textarea");
    taT.rows = 1;
    taT.value = field.it;
    taT.placeholder = "Es. Linux, CIS, Automation";
    taT.spellcheck = false;
    taT.setAttribute("aria-label", field.label);
    taT.addEventListener("input", function () {
      field.it = taT.value;
      wrap.classList.toggle("changed", isChanged(field));
      clearStatus();
      refreshBar();
      grow(taT);
    });
    wrap.appendChild(taT);
    requestAnimationFrame(function () { grow(taT); });
    return wrap;
  }

  var row = document.createElement("div");
  row.className = "row2";

  ["it", "en"].forEach(function (lang) {
    var cell = document.createElement("div");
    cell.className = "cell";
    var tag = document.createElement("span");
    tag.className = "lang";
    tag.textContent = lang === "it" ? "IT" : "EN";
    var ta = makeArea(field, lang);
    cell.appendChild(ta);
    cell.appendChild(tag);
    row.appendChild(cell);
    requestAnimationFrame(function () { grow(ta); });
  });

  wrap.appendChild(row);
  return wrap;
}

function renderSettingsBlock() {
  var b = document.createElement("section");
  b.className = "block";
  var h = document.createElement("h2");
  h.textContent = "Impostazioni — email e profili social";
  b.appendChild(h);

  Object.keys(state.data.settings).forEach(function (name) {
    var field = { key: settingId(name), label: SETTING_LABELS[name] || name, kind: "setting" };
    var wrap = document.createElement("div");
    wrap.className = "field" + (state.data.settings[name] !== state.settingsBase[name] ? " changed" : "");
    var lab = document.createElement("label");
    lab.className = "flabel";
    lab.textContent = field.label;
    wrap.appendChild(lab);

    var ta = document.createElement("textarea");
    ta.rows = 1;
    ta.value = state.data.settings[name];
    ta.spellcheck = false;
    ta.dataset.setting = name;
    ta.addEventListener("input", function () {
      state.data.settings[name] = ta.value;
      wrap.classList.toggle("changed", ta.value !== state.settingsBase[name]);
      clearStatus();
      refreshBar();
      grow(ta);
    });
    wrap.appendChild(ta);
    b.appendChild(wrap);
    requestAnimationFrame(function () { grow(ta); });
  });
  return b;
}

function selectPage(id) {
  state.pageId = id;
  var tabs = document.querySelectorAll(".tab");
  tabs.forEach(function (t) { t.classList.toggle("active", t.dataset.id === id); });

  var content = document.getElementById("content");
  content.textContent = "";
  var page = state.data.pages.filter(function (p) { return p.id === id; })[0];
  if (!page) return;

  if (id === "contatti" && state.data.settings && Object.keys(state.data.settings).length) {
    content.appendChild(renderSettingsBlock());
  }

  page.blocks.forEach(function (b) {
    var sec = document.createElement("section");
    sec.className = "block";
    var h = document.createElement("h2");
    h.textContent = b.title;
    sec.appendChild(h);
    b.fields.forEach(function (f) { sec.appendChild(renderField(f)); });
    content.appendChild(sec);
  });

  document.getElementById("search").value = "";
  applyFilter();
}

function applyFilter() {
  var q = document.getElementById("search").value.trim().toLowerCase();
  var blocks = document.querySelectorAll("#content .block");
  blocks.forEach(function (sec) {
    var any = false;
    sec.querySelectorAll(".field").forEach(function (f) {
      var ok = !q || (f.dataset.search || "").indexOf(q) !== -1 || f.textContent.toLowerCase().indexOf(q) !== -1;
      f.style.display = ok ? "" : "none";
      if (ok) any = true;
    });
    if (sec.querySelector(".field")) sec.style.display = any ? "" : "none";
  });
}

function renderTabs() {
  var nav = document.getElementById("tabs");
  nav.textContent = "";
  state.data.pages.forEach(function (p) {
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "tab";
    btn.dataset.id = p.id;
    btn.textContent = p.label;
    btn.addEventListener("click", function () { selectPage(p.id); });
    nav.appendChild(btn);
  });
}

function collectUpdates() {
  var updates = [];
  state.data.pages.forEach(function (pg) {
    pg.blocks.forEach(function (b) {
      b.fields.forEach(function (f) {
        if (isChanged(f) && f.key.indexOf("new.") !== 0) {
          updates.push({ key: f.key, kind: f.kind || "text", it: f.it, en: f.en, label: f.label });
        }
      });
    });
  });
  return updates;
}

function collectSettings() {
  var changed = {};
  Object.keys(state.data.settings).forEach(function (k) {
    if (state.data.settings[k] !== state.settingsBase[k]) changed[k] = state.data.settings[k];
  });
  return changed;
}

function collectNewProject() {
  var out = {};
  state.data.pages.forEach(function (pg) {
    pg.blocks.forEach(function (b) {
      b.fields.forEach(function (f) {
        if (f.key.indexOf("new.") === 0) out[f.key] = { it: f.it || "", en: f.en || "" };
      });
    });
  });
  return out;
}

function reloadData(keepPage) {
  return fetchData().then(function (d) {
    state.data = d;
    rememberBase();
    renderTabs();
    var exists = state.data.pages.some(function (p) { return p.id === keepPage; });
    selectPage(exists ? keepPage : state.data.pages[0].id);
    refreshBar();
  });
}

function doSave() {
  var updates = collectUpdates();
  var settings = collectSettings();
  var newproject = collectNewProject();
  var btn = document.getElementById("save");
  var st = document.getElementById("status");
  btn.disabled = true;
  st.className = "status";
  st.textContent = "Salvataggio in corso…";
  fetch("/api/save", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ updates: updates, settings: settings, newproject: newproject })
  }).then(function (r) { return r.json(); }).then(function (res) {
    if (res.ok) {
      var bits = [];
      if (res.saved) bits.push(res.saved === 1 ? "1 testo aggiornato" : res.saved + " testi aggiornati");
      if (res.created) bits.push("nuovo progetto" + (res.num ? " " + res.num : "") + " aggiunto");
      if (res.deleted) bits.push(res.deleted === 1 ? "1 scheda rimossa" : res.deleted + " schede rimosse");
      st.dataset.lock = "1";
      st.className = "status ok";
      st.textContent = "Salvato" + (bits.length ? ": " + bits.join(", ") : "") + ". Ora apri il sito e premi F5.";
      reloadData(state.pageId);
    } else {
      refreshBar();
      st.dataset.lock = "1";
      st.className = "status err";
      st.textContent = "Non ho salvato nulla: " + (res.errors || []).join(" · ");
    }
  }).catch(function (err) {
    st.dataset.lock = "1";
    st.className = "status err";
    st.textContent = "Errore di salvataggio: " + err;
    refreshBar();
  });
}

document.addEventListener("DOMContentLoaded", function () {
  document.getElementById("search").addEventListener("input", applyFilter);
  document.getElementById("save").addEventListener("click", doSave);
  window.addEventListener("beforeunload", function (e) {
    if (changedCount() > 0) { e.preventDefault(); e.returnValue = ""; }
  });
  reloadData(null).catch(function (err) {
    document.getElementById("status").textContent = "Errore nel caricamento: " + err;
  });
});
</script>
</body>
</html>
"""


# --------------------------------------------------------------------------
# Server locale
# --------------------------------------------------------------------------

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def log_message(self, *args):
        pass

    def send_bytes(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, code, obj):
        self.send_bytes(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/__editor", "/__editor/"):
            self.send_bytes(200, UI_HTML.encode("utf-8"), "text/html; charset=utf-8")
        elif path == "/api/data":
            try:
                self.send_json(200, build_data())
            except Exception as exc:  # errore leggibile nell'editor
                self.send_json(500, {"error": str(exc)})
        else:
            super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        if path != "/api/save":
            self.send_json(404, {"ok": False, "errors": ["Percorso sconosciuto"]})
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            result = save_all(payload)
            self.send_json(200, result)
        except Exception as exc:
            self.send_json(500, {"ok": False, "saved": 0, "errors": [str(exc)]})


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    no_browser = "--no-browser" in sys.argv[1:]
    start_port = int(args[0]) if args else 8765
    server = None
    port = start_port
    for candidate in range(start_port, start_port + 25):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", candidate), Handler)
            port = candidate
            break
        except OSError:
            continue
    if server is None:
        print("Nessuna porta libera tra %d e %d." % (start_port, start_port + 24))
        sys.exit(1)

    url = "http://127.0.0.1:%d/__editor" % port
    print("")
    print("  Editor dei testi CASPA attivo.")
    print("  Nel browser:  %s" % url)
    print("  Per chiudere: premi Ctrl+C in questa finestra.")
    print("")
    if not no_browser:
        threading.Timer(0.7, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nEditor chiuso. Puoi chiudere questa finestra.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
