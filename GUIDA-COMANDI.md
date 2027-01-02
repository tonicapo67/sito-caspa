# CASPA — Guida per lavorare al sito e aggiornarlo da solo

La guida è in due parti:

- **Parte 1 — Il modo facile: l'editor visuale** (consigliato): scrivi i testi in un modulo
  nel browser e premi Salva. Non serve sapere cosa c'è dentro i file.
- **Parte 2 — Pubblicare online**: i comandi per mettere il sito su internet e aggiornarlo.

In fondo trovi il **metodo avanzato** per chi vuole modificare direttamente i file.

---

# Parte 1 — Il modo facile: l'editor visuale

Nel pacchetto c'è un piccolo programma, `modifica.py`, che apre nel browser una pagina
con **tutti i testi del sito** divisi per sezione. Tu riempi i campi e premi Salva:
il sito viene aggiornato automaticamente (italiano e inglese insieme).

## 1. Avviarlo

1. Apri il **Terminale** (Linux Lite: Menu → Terminale, oppure `Ctrl+Alt+T`).
2. Entra nella cartella del sito e avvia l'editor. Se l'avevi messa in Documenti:

   ```bash
   cd ~/Documents/sito-cyber
   python3 modifica.py
   ```

   Se invece l'hai lasciata in Scaricati (dove l'hai scompattata):

   ```bash
   cd ~/Downloads/sito-cyber
   python3 modifica.py
   ```

3. Compare una scritta come:

   ```
   Editor dei testi CASPA attivo.
   Nel browser:  http://127.0.0.1:8765/__editor
   Per chiudere: premi Ctrl+C in questa finestra.
   ```

   e si apre da solo Firefox sulla pagina **CASPA · Editor dei testi**.
   Se non si apre, copia l'indirizzo `http://127.0.0.1:8765/__editor` nella barra di Firefox.

> Non serve internet. L'editor gira sul tuo computer e modifica i file della cartella.
> Se la porta 8765 è occupata, ne sceglie un'altra e ti mostra l'indirizzo giusto.

## 2. Come si usa

1. In alto ci sono le schede: **Profilo · Progetti · Formazione · Attività operative ·
   Università · Contatti · Home — altri testi · Menu e piè di pagina**.
2. Ogni riquadro ha un titolo (per esempio «Finestra S-01 — Percorso di studi»)
   e uno o più campi. Ogni campo ha due caselle affiancate:
   - **IT** a sinistra → il testo italiano;
   - **EN** a destra → il testo inglese.
3. Scrivi nelle caselle. Per andare a capo premi Invio (va a capo anche sul sito).
   Il testo è semplice: lettere, numeri e punteggiatura, senza simboli particolari.
4. Quando hai finito, premi il pulsante giallo **«Salva modifiche»** in basso a destra.
   Diventa verde con scritto «Salvato: N testi aggiornati».
5. Clicca **«Apri il sito ↗»** in alto a destra (oppure torna sulla pagina del sito e premi F5):
   vedrai subito le modifiche. Con **EN** in alto a destra controlli la versione inglese.
6. Per chiudere l'editor: torna nel Terminale e premi **Ctrl+C**, poi chiudi la finestra.

La ricerca in alto («Cerca un testo da modificare…») filtra i campi della scheda aperta:
utile per trovare al volo, per esempio, «email» o «P-03».

### Aggiungere un progetto (scheda «Progetti»)

1. Apri la scheda **Progetti** e scorri fino al riquadro
   **«Aggiungi un nuovo progetto — sarà P-01»** (il numero lo calcola l'editor).
2. Scegli l'**Area** (Difesa, Offensiva, Ricerca, Tooling): decide il filtro della scheda.
   Scegli il **Colore dello stato**: In corso (giallo), Completato (verde), Prototipo (azzurro).
3. Compila, in italiano **e** in inglese: **Stato** (per esempio «In corso» / «In progress»),
   **Titolo**, **Descrizione**, **Tag** (separati da virgola, uguali nelle due lingue) e
   **Categoria e anno** (per esempio «Difesa · 2027»). Tutti i campi sono obbligatori:
   se ne manca uno, il messaggio rosso dice quale.
4. Lascia spuntato **«Nascondi il riquadro Work in progress»** quando inserisci il primo
   progetto vero: al salvataggio la nota sparisce e nascono la griglia e la barra dei filtri.
5. Premi **«Salva modifiche»**. L'editor scrive la scheda in `projects.html`, aggiunge le
   voci inglesi `projects.pN.*` in `assets/js/i18n.js` e ricarica l'elenco: compare il
   riquadro **«Scheda progetto P-01»** con i suoi campi.
6. Da lì puoi correggere titolo, descrizione, stato, tag e categoria quando vuoi.
   Per togliere una scheda: spunta **«Rimuovi questa scheda»** e salva (se era l'ultima,
   spariscono anche filtri e griglia).

Dopo aver aggiunto un progetto, per farlo visitare a Google puoi andare in Search Console →
**Controllo URL** → incollare `https://tonicapo67.github.io/sito-caspa/projects.html` →
**Richiedi indicizzazione** (facoltativo: Google la rilegge anche da solo).

## 3. Qualche consiglio

- **Le modifiche non si vedono?** Nel sito premi `Ctrl+F5` (ricarica senza memoria).
- **In basso compare un messaggio rosso** («Non ho salvato nulla: …»)? Vuol dire che quella volta
  il sito non è stato toccato. Chiudi l'editor con `Ctrl+C` nel Terminale, riavvialo con
  `python3 modifica.py` e riprova.
- **Hai sbagliato e vuoi tornare indietro?** Non premere Salva: chiudi la scheda.
  Dopo aver salvato, la copia di sicurezza è nel capitolo «Ripristinare» più avanti
  (se lavori con Git) oppure tieni una copia della cartella.
- **Non toccare** le cartelle `assets` e i file `.html` quando usi l'editor: ci pensa lui.
- **Curiosità su come funziona:** il testo italiano vive nelle pagine `.html`, quello inglese
  in `assets/js/i18n.js`. L'editor aggiorna entrambi: per questo non devi più farlo a mano.

---

# Parte 2 — Pubblicare online con GitHub Pages

## 1. Cosa serve (una volta sola)

| Strumento | Come si ottiene su Linux Lite |
| --- | --- |
| **Git** | `sudo apt install -y git` |
| **Account GitHub** (gratis) | https://github.com/signup |

## 2. Prima pubblicazione

1. Apri il **Terminale** ed entra nella cartella del sito:

   ```bash
   cd ~/Documents/sito-cyber
   ```

   (oppure `cd ~/Downloads/sito-cyber` se è rimasta lì).

2. Imposta la tua identità (una volta sola):

   ```bash
   git config --global user.name "CASPA"
   git config --global user.email "tonicapo@hotmail.com"
   ```

   > L'email nei commit è pubblica su GitHub. Se preferisci non mostrarla, dopo aver creato
   > l'account GitHub usa `TUOUTENTE@users.noreply.github.com`.

3. Crea la prima versione del sito:

   ```bash
   git init
   git add .
   git commit -m "Prima versione del sito CASPA"
   git branch -M main
   ```

4. Nel browser vai su https://github.com/new e crea il repository:
   - **Repository name:** `sito-caspa`
   - visibilità **Public**
   - **non** spuntare "Add a README file"
   - clicca **Create repository**

5. Torna nel Terminale e collega il repository (sostituisci `TUOUTENTE` con il tuo nome utente GitHub):

   ```bash
   git remote add origin https://github.com/TUOUTENTE/sito-caspa.git
   git push -u origin main
   ```

   Al primo invio il terminale chiede `Username` e `Password`:
   - `Username`: il tuo nome utente GitHub;
   - `Password`: **non** la password dell'account, ma un *token personale*. Per crearlo:
     GitHub → foto profilo → **Settings** → **Developer settings** → **Personal access tokens**
     → **Tokens (classic)** → **Generate new token (classic)** → spunta **repo** →
     **Generate token** → copialo e incollalo come password (non si vede mentre lo incolli).

   *Alternativa più comoda:* `sudo apt install -y gh`, poi `gh auth login`
   (scegli GitHub.com → HTTPS → Login with a web browser) e infine `gh auth setup-git`.

6. Attiva GitHub Pages: nel repository → **Settings** → **Pages** →
   **Source** = `Deploy from a branch`, **Branch** = `main`, cartella **/ (root)** → **Save**.

7. Dopo 1–2 minuti il sito è online su `https://TUOUTENTE.github.io/sito-caspa/`.

## 3. Aggiornare il sito (ogni volta)

Dopo aver modificato i testi con l'editor e controllato il risultato:

```bash
cd ~/Documents/sito-cyber
git add .
git commit -m "Descrizione di cosa hai cambiato"
git push
```

Dopo 1–2 minuti il sito online è aggiornato (`Ctrl+F5` nel browser).

## 4. Comandi Git utili

| Comando | Cosa fa |
| --- | --- |
| `git status` | elenca i file modificati e non ancora pubblicati |
| `git diff` | mostra le differenze rispetto all'ultima versione salvata |
| `git log --oneline` | elenco delle versioni salvate, dalla più recente |
| `git restore nomefile` | annulla le modifiche a un file non ancora pubblicate |
| `git restore .` | annulla tutte le modifiche non ancora pubblicate (attenzione: si perdono) |

Ripristinare una versione precedente che funzionava:

```bash
git log --oneline
git restore --source=CODICE -- .
git add .
git commit -m "Ripristino versione funzionante"
git push
```

(`CODICE` è la sigla di 7 caratteri che vedi in `git log --oneline`.)

## 5. Alternativa senza comandi: Netlify Drop

1. Vai su https://app.netlify.com/drop
2. Trascina la cartella `sito-cyber` (dal gestore file) nell'area di caricamento: il sito è
   online in pochi secondi con un indirizzo `https://...netlify.app`.
3. Per aggiornarlo: ripeti il trascinamento (senza account ottieni un nuovo indirizzo;
   con un account gratuito: **Claim site** → **Deploys** → trascina di nuovo la cartella).

## 6. Dominio personalizzato (facoltativo, più avanti)

1. GitHub → repository → **Settings → Pages → Custom domain**: scrivi il dominio (es. `caspa.it`) e salva.
2. Nel pannello del provider del dominio aggiungi i record DNS che GitHub indica
   (in genere `CNAME` per `www` verso `TUOUTENTE.github.io` e record `A` per la radice).
3. Attendi la verifica e attiva **Enforce HTTPS**.

## 7. Se qualcosa va storto (pubblicazione)

- **`git: command not found`:** `sudo apt install -y git`.
- **`cd: ~/Documenti: File o directory non esistente`:** il sistema è in inglese:
  la cartella si chiama `~/Documents` (e `~/Downloads` al posto di `~/Scaricati`).
- **`Permission denied` durante il push:** manca il token personale (vedi punto 2, passo 5).
- **La pubblicazione non parte:** controlla di essere nella cartella giusta (`ls` deve mostrare
  `index.html` e `assets`) e che il repository si chiami come nell'indirizzo (`git remote -v`).

---

# Metodo avanzato — modificare direttamente i file

Serve solo se vuoi cambiare cose che l'editor non mostra (per esempio la grafica, i colori,
aggiungere nuove schede). I testi si possono modificare senza problemi dall'editor.

## A. Aprire i file con Geany

```bash
sudo apt install -y geany        # una volta sola
cd ~/Documents/sito-cyber
geany index.html
```

Geany è un editor leggero. Per aprire un file preciso a una riga precisa:
`geany +142 index.html` (porterà il cursore sulla riga 142).

## B. Dove si modifica cosa

| Cosa vuoi cambiare | File da aprire |
| --- | --- |
| Colori e stile grafico | `assets/css/style.css` (variabili all'inizio, sotto `:root`) |
| Email e profili social | `assets/js/config.js` (oppure scheda «Contatti» dell'editor) |
| Struttura e testi di una pagina | `index.html`, `projects.html`, `training.html`, `operations.html`, `university.html`, `contact.html` |
| Traduzione inglese | `assets/js/i18n.js` |

## C. La regola del bilinguismo (se modifichi a mano)

- L'**italiano** sta nel file `.html`, dentro l'elemento con `data-i18n="chiave"`.
- L'**inglese** sta in `assets/js/i18n.js`, alla stessa identica `"chiave"`.
- Se cambi l'italiano ma non l'inglese, in inglese resta il testo vecchio.
- Se una chiave inglese manca, in inglese compare l'italiano: il sito non si rompe.

**Esempio** — cambio lo slogan grande della Home:

1. In `index.html` cerco `home.title2` e trovo:
   `<span class="outline" data-i18n="home.title2">con rigore.</span>`
   cambio il testo italiano in: `con metodo.`
2. In `assets/js/i18n.js` cerco `"home.title2"` e trovo `"home.title2": "with rigor.",`
   cambio in: `"home.title2": "with method.",`
3. Salvo entrambi (`Ctrl+S`) e ricarico il browser (`F5`).

**Attenzione alla sintassi in `i18n.js`:** ogni voce finisce con una virgola, si usano i doppi apici
dritti `"..."` e gli apici doppi dentro il testo si scrivono `&ldquo;` / `&rdquo;`.
Se il sito si blocca dopo una modifica a `i18n.js`, quasi sempre manca una virgola.

## D. Aggiungere o modificare un progetto a mano

Dal 2 gennaio 2027 i progetti si aggiungono dall'editor (vedi Parte 1, «Aggiungere un
progetto»). Questa sezione spiega **cosa scrive l'editor**, utile per capire l'HTML.

In `projects.html` ogni progetto è un blocco `<article class="card" data-category="…">`:

```html
<article class="card" data-category="ricerca" data-reveal>
  <div class="card-top">
    <span class="card-num">P-07</span>
    <span class="badge badge--proto" data-i18n="projects.p7.status">Prototipo</span>
  </div>
  <h2 class="card-title" data-i18n="projects.p7.title">Titolo del progetto</h2>
  <p class="card-text" data-i18n="projects.p7.desc">Descrizione.</p>
  <ul class="tag-list">
    <li class="tag">Linux</li><li class="tag">CIS</li>
  </ul>
  <p class="card-meta" data-i18n="projects.p7.cat">Ricerca · 2027</p>
</article>
```

- `data-category`: `difesa`, `offensiva`, `ricerca` o `tooling` — è quello che leggono i filtri;
- `data-i18n="projects.pN.*"` sono i «ganci» del bilinguismo: l'italiano sta nel testo visibile,
  l'inglese in `assets/js/i18n.js` con la stessa identica chiave;
- `badge--progress` = In corso (giallo), `badge--done` = Completato (verde),
  `badge--proto` = Prototipo (azzurro);
- i tag `<li class="tag">…</li>` sono liberi e non si traducono;
- la barra dei filtri è `<div class="filters">` con pulsanti `data-filter="…"`; la griglia è
  `<div class="grid-3">`. Se non restano schede, l'editor toglie entrambi.

Poi in `assets/js/i18n.js` stanno le stesse chiavi con i testi inglesi, per esempio
`"projects.p7.title": "Project title",`.

---

# Note tecniche

- Accessibilità: skip link, focus visibile, attributi ARIA, contrasto elevato,
  rispetto di `prefers-reduced-motion`.
- Animazioni: sweep del radar, ticker, comparsa delle sezioni allo scroll.
- Nessun JavaScript di terze parti, nessun cookie, nessun analytics.
- Il selettore lingua salva la preferenza in `localStorage` con la chiave `sito-cyber-lang`.
- L'editor (`modifica.py`) usa solo Python 3, si apre solo su `127.0.0.1` e non lascia
  nulla in esecuzione dopo `Ctrl+C`.
- I font (Barlow Condensed, Inter, JetBrains Mono) arrivano da Google Fonts: se preferisci
  zero richieste esterne, scarica i file `.woff2` e ospitali in `assets/fonts/`.
