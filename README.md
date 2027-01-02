# CASPA — sito di cybersecurity — guida rapida

Sito statico bilingue (italiano / inglese) con tema scuro di impostazione istituzionale.
Nessun database, nessun cookie, nessun tracciamento, nessuna dipendenza da installare.

## Da dove partire

Leggi **`INIZIA-QUI.md`**: il progetto in un foglio solo, in 4 fasi (cartella di lavoro,
Netlify Drop, editor dei testi, aggiornamenti).

## Modificare i testi (modo facile)

Dalla cartella del sito:

```bash
python3 modifica.py
```

Si apre nel browser l'**editor dei testi**: schede per sezione, campi affiancati
italiano / English e pulsante «Salva modifiche». Non serve toccare i file.
Nella scheda **Progetti** c'è anche **«Aggiungi un nuovo progetto»**: compili i campi e
l'editor crea la scheda P-xx, la barra dei filtri e le voci inglesi.
Guida completa in `GUIDA-COMANDI.md` (Parte 1).

## Anteprima locale

- Apri `index.html` nel browser, oppure
- dalla cartella del progetto: `python3 -m http.server 8000` e visita `http://localhost:8000`

La lingua si cambia dal selettore `IT / EN` in alto a destra e viene ricordata nel browser.
Per forzare l'inglese via URL: `index.html?lang=en`.

Per il ciclo di lavoro completo (editor, anteprima, comandi Git, pubblicazione online)
vedi **`GUIDA-COMANDI.md`** nella stessa cartella.

## Struttura del progetto

| File | Contenuto |
| --- | --- |
| `index.html` | Home: hero, profilo (tre finestre cliccabili da popolare), aree di attività, progetti in evidenza, percorsi, contatto |
| `projects.html` | Archivio progetti con filtri per area |
| `training.html` | Catalogo percorsi, metodo, destinatari |
| `operations.html` | Attività operative, metodo di ingaggio, regole di ingaggio |
| `university.html` | Collaborazioni universitarie e proposte per studenti e docenti |
| `notes.html` | Note e appunti: prima nota «Come ho fatto CASPA» |
| `contact.html` | Email, canali, guida su cosa scrivere, segnalazioni responsabili |
| `assets/css/style.css` | Tutto lo stile (palette, tipografia, layout, animazioni, responsive) |
| `assets/js/config.js` | **Email e profili social**: unico punto da modificare |
| `assets/js/i18n.js` | Dizionario inglese (i testi italiani sono nelle pagine HTML) |
| `assets/js/main.js` | Lingua, menu mobile, filtri progetti, finestre del profilo, comparse allo scroll |
| `assets/img/favicon.svg` | Favicon (il logo è un SVG inline nelle pagine) |
| `assets/img/og-image.png` | Immagine di anteprima per i link condivisi (1200×630) |
| `robots.txt` | Regole per i motori di ricerca (indica anche la sitemap) |
| `sitemap.xml` | Elenco degli indirizzi del sito per i motori di ricerca |
| `modifica.py` | Editor visuale dei testi: si avvia con `python3 modifica.py` e scrive nei file del sito; gestisce anche le schede progetto (nuove, tag, rimozione) |
| `INIZIA-QUI.md` | Il progetto in un foglio solo: 4 fasi, dalla cartella di lavoro al sito online |
| `COMANDI-TERMINALE.md` | Tutti i comandi da terminale (Linux Lite) per le 4 fasi |
| `GUIDA-COMANDI.md` | Guida passo passo: editor visuale, pubblicazione con Git, metodo avanzato |

## Da personalizzare prima di pubblicare

1. **Nome** — il sito è già impostato su **CASPA** in tutte le pagine `.html`
   (testata, footer, `<title>`, meta) e in `assets/js/i18n.js` (voci `meta.*`).
   Per cambiarlo: ricerca e sostituzione di `CASPA`.
2. **Email e social** — l'email è già impostata su `tonicapo@hotmail.com` e il profilo GitHub
   su `https://github.com/tonicapo67`, entrambi in `assets/js/config.js`: i link del sito si
   aggiornano da soli. LinkedIn non è configurato; se serve, aggiungi `linkedin` in `config.js`.
3. **Profilo (finestre vuote)** — in `index.html` la sezione Profilo contiene tre finestre cliccabili
   `S-01`, `S-02`, `S-03` (Percorso di studi, Certificazioni, Aree di specializzazione).
   - Per popolarne una: dentro il pulsante `<button ... data-slot="s1">` sostituisci
     `<span class="slot-placeholder" data-i18n="home.slots.empty">Contenuto da aggiungere</span>`
     con `<span class="slot-text" data-i18n="home.slots.s1.body">Testo italiano…</span>`
     e aggiungi in `i18n.js` la voce `"home.slots.s1.body": "English text…",`.
   - La finestra di dettaglio mostra automaticamente lo stesso contenuto della scheda: si modifica un solo punto.
   - Si possono usare semplici tag come `<br>` (a capo) e `<strong>` (grassetto).
   - Si applica lo stesso schema per `s2` e `s3` (`home.slots.s2.body`, `home.slots.s3.body`).
   - Per aggiungere altre finestre: copia un blocco `<button class="card slot-card" data-slot="...">`.
4. **Progetti** — si aggiungono dall'editor (scheda **Progetti** → riquadro
   **«Aggiungi un nuovo progetto»**): compili area, stato, titolo, descrizione, tag e
   categoria in italiano e inglese e premi Salva. L'editor crea la scheda `P-xx` in
   `projects.html` e le voci `projects.pN.*` in `i18n.js` (con filtri e griglia se mancano).
   - A mano: `data-category="..."` sulle schede e `data-filter="..."` sui pulsanti
     (valori usati: `difesa`, `offensiva`, `ricerca`, `tooling`; `all` mostra tutto).
   - Classi stato: `badge--done` (completato), `badge--progress` (in corso), `badge--proto` (prototipo).
   - La Home mostra il riquadro «Work in progress» (`projects.wip.*`): quando ci sono
     progetti veri si può sostituire con le schede in evidenza.
5. **Formazione** — `training.html`, schede `T-01 … T-04`, passi del metodo e destinatari;
   testi EN nelle voci `training.*`.
6. **Attività operative** — `operations.html`, quattro servizi, cinque fasi e regole di ingaggio;
   testi EN nelle voci `operations.*`.
7. **Università** — `university.html`: sostituisci le tre righe segnaposto del pannello
   Collaborazioni con ateneo, attività e anno reali; aggiorna o rimuovi il badge
   "Sezione da compilare" (`university.collab.badge`) e la nota (`university.collab.note`).
8. **Contatti** — `contact.html` (testi, tempi di risposta, segnalazioni).
9. **Note** — `notes.html`: la prima nota è «Come ho fatto CASPA» (paragrafi + riquadro
   «In sintesi»); i testi inglesi sono nelle voci `notes.*` di `i18n.js`. Per una nuova nota
   si copia la sezione e si aggiungono le relative voci.
10. **Logo e favicon** — il marchio è un SVG esagonale con reticolo, ripetuto in testata e footer
    di ogni pagina. Sostituiscilo con il tuo (o modifica i colori in `style.css`).
11. **Testi inglesi** — ogni volta che cambi un testo italiano, aggiorna la voce corrispondente
    in `assets/js/i18n.js`.

## Come funzionano le traduzioni

- L'**italiano** è il testo scritto direttamente nelle pagine HTML.
- L'**inglese** vive nel dizionario `window.SITE_I18N.en` di `assets/js/i18n.js`.
- Ogni elemento traducibile ha `data-i18n="chiave"`. Gli attributi (title, description,
  aria-label) usano `data-i18n-attr="attributo:chiave"`.
- Se una chiave inglese manca, lo script mostra automaticamente l'italiano.
- I valori vengono inseriti come HTML: puoi usare entità (`&ldquo;`, `&rarr;`) e semplici tag.
- Per aggiungere una chiave: mettila nell'HTML con `data-i18n="nuova.chiave"` e aggiungi
  `"nuova.chiave": "Testo inglese"` in `i18n.js`. Attenzione a virgole e virgolette.

## SEO e anteprime social

Tutte le pagine hanno `<title>`, meta description, `link rel="canonical"`, i tag Open Graph
e Twitter Card con l'immagine `assets/img/og-image.png` (1200×630). Nella radice ci sono
`robots.txt` e `sitemap.xml`: quando aggiungi o modifichi una pagina, aggiorna il suo
`lastmod` nella sitemap.

In `index.html` c'è il tag `google-site-verification` di Google Search Console: la proprietà
`https://tonicapo67.github.io/sito-caspa/` è verificata, la sitemap è stata inviata e le pagine
sono state segnalate per l'indicizzazione.

## Pubblicazione

Il sito è fatto di soli file statici: qualsiasi hosting statico va bene.

- **GitHub Pages** — crea un repository, carica il contenuto della cartella, poi
  Settings → Pages → Deploy from a branch → `main` / `root`. Indirizzo: `https://utente.github.io/repo/`.
- **Netlify / Cloudflare Pages** — trascina la cartella nell'area di upload oppure collega il
  repository; comando di build vuoto, cartella di pubblicazione `/`.
- **Dominio personalizzato** — nel pannello dell'hosting aggiungi il dominio e configura i record
  DNS indicati (in genere `CNAME` per `www` e record `A`/`ALIAS` per la radice). HTTPS è automatico
  su GitHub Pages, Netlify e Cloudflare Pages.

### Miglioramenti consigliati dopo la pubblicazione

- Se vuoi un modulo di contatto senza gestire un server: Netlify Forms (attributo `data-netlify="true"`)
  o Formspree. Oggi il sito usa solo link `mailto:`.
- Per una SEO bilingue più forte si possono creare due versioni con URL dedicati (`/it/` e `/en/`)
  invece del cambio lingua via JavaScript.
- I font (Barlow Condensed, Inter, JetBrains Mono) arrivano da Google Fonts: se preferisci
  zero richieste esterne, scarica i file `.woff2` e ospitali in `assets/fonts/`.

## Note tecniche

- Accessibilità: skip link, focus visibile, attributi ARIA, contrasto elevato,
  rispetto di `prefers-reduced-motion`.
- Animazioni: sweep del radar, ticker, comparsa delle sezioni allo scroll (disattivate con
  "riduci movimento" attivo nel sistema operativo).
- Nessun JavaScript di terze parti, nessun cookie, nessun analytics.
- Il selettore lingua salva la preferenza in `localStorage` con la chiave `sito-cyber-lang`.
