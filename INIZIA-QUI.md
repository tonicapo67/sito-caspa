# CASPA — INIZIA QUI

Un solo foglio per partire. Il sito è già costruito: qui c'è il progetto dall'inizio
alla fine, nell'ordine in cui conviene fare le cose.

> Preferisci la linea di comando? Tutti i comandi di queste 4 fasi sono in
> **`COMANDI-TERMINALE.md`**.

---

## 1. Il progetto in breve

**Cos'è.** CASPA è un sito vetrina di cybersecurity, bilingue italiano / English,
con tema scuro di impostazione istituzionale. Non ha database né server: sono file
statici, quindi si può pubblicare gratis e si aggiorna copiando i file.

**Le sette pagine**

| Pagina | A cosa serve |
| --- | --- |
| `index.html` — Home | Presentazione, profilo a finestre, aree di attività, progetti in evidenza |
| `projects.html` — Progetti | Archivio dei progetti con filtri per area (Difesa, Offensiva, Ricerca, Tooling) |
| `training.html` — Formazione | Percorsi, metodo, destinatari |
| `operations.html` — Attività operative | Servizi, fasi di ingaggio, regole ed etica |
| `university.html` — Università | Collaborazioni e proposte per studenti e docenti |
| `notes.html` — Note | Appunti e approfondimenti: la prima nota «Come ho fatto CASPA» |
| `contact.html` — Contatti | Email, canali, come scrivere, segnalazioni |

**Com'è fatto dentro** (in ordine, dal generale al particolare)

1. Le pagine `.html` = scheletro e testi italiani.
2. `assets/css/style.css` = grafica (colori, caratteri, animazioni, adattamento al telefono).
3. `assets/js/main.js` = funzionamenti (cambio lingua IT/EN, menu mobile, filtri, finestre del profilo).
4. `assets/js/i18n.js` = tutti i testi inglesi, con la stessa chiave dei testi italiani.
5. `assets/js/config.js` = email e profili social.
6. `modifica.py` = l'editor visuale dei testi: si apre nel browser e aggiorna da solo i punti 1 e 4.
7. `GUIDA-COMANDI.md` = guida estesa (editor, pubblicazione, metodo avanzato).

**Regola d'oro:** per i testi non si aprono i file. Si usa l'editor (uno solo comando,
qui sotto). Gli altri file si toccano solo per cambiare grafica o struttura.

---

## 2. Il percorso in 4 fasi

| Fase | Cosa fai | Tempo | Comandi |
| --- | --- | --- | --- |
| 1 | Cartella di lavoro pulita in Documenti | 2 min | nessuno |
| 2 | Pubblichi online con Netlify Drop | 3 min | nessuno |
| 3 | Riempi i testi con l'editor | quando vuoi | `python3 modifica.py` |
| 4 | Aggiorni il sito online | 1 min | nessuno |

### Fase 1 — Cartella di lavoro pulita (solo mouse)

1. Apri il gestore file e vai in **Documenti**. Se c'è la vecchia cartella `sito-cyber`,
   clic destro → **Sposta nel cestino** (elimini la versione vecchia, senza perdere nulla
   perché i tuoi testi sono ancora nella chat come allegati).
2. Vai in **Download**. Clic destro su `sito-cyber.zip` → **Estrai qui**.
   Compare la cartella `sito-cyber`.
3. Trascina la cartella `sito-cyber` in **Documenti**.
4. Doppio clic su Documenti → `sito-cyber` → `index.html`: si apre Firefox con la home
   di CASPA. Se la vedi, la fase è fatta.

### Fase 2 — Online in tre minuti (solo mouse)

1. In Firefox apri **`https://app.netlify.com/drop`**
2. Trascina la cartella `sito-cyber` (da Documenti) nell'area della pagina.
3. Aspetta qualche secondo: compare un indirizzo tipo `https://nome-a-caso.netlify.app`.
   Quello è il tuo sito online, già visibile a tutti.
4. Per non perdere l'indirizzo: crea un account gratuito e clicca **Claim site**.

### Fase 3 — Modificare i testi (un comando)

1. In Documenti, clic destro sulla cartella `sito-cyber` → **Apri terminale qui**.
   (Se non c'è la voce: apri il Terminale e scrivi `cd ~/Documents/sito-cyber`.)
2. Scrivi e premi Invio:

   ```bash
   python3 modifica.py
   ```

   Si apre Firefox con la pagina **CASPA · Editor dei testi**.
3. Scegli la scheda in alto (**Profilo, Progetti, Formazione, Attività operative,
   Università, Note, Contatti, Home — altri testi, Menu e piè di pagina**).
4. Nei campi scrivi a sinistra **IT** (italiano) e a destra **EN** (inglese).
   Invio va a capo anche sul sito.
   Nella scheda **Progetti** c'è anche il riquadro **«Aggiungi un nuovo progetto»**:
   compili i campi e al salvataggio l'editor crea la scheda P-xx con i filtri.
5. Premi il pulsante giallo **«Salva modifiche»**: diventa verde con «Salvato».
6. Torna sul sito e premi **F5** (Ctrl+F5 se non cambia nulla). Clicca **EN** in alto a destra
   per controllare l'inglese.
7. Per spegnere l'editor: torna nel Terminale e premi **Ctrl+C**.

### Fase 4 — Aggiornare il sito online (solo mouse)

Dopo ogni sessione di modifiche: torna su Netlify (netlify.com → il tuo sito →
**Deploys**) e trascina di nuovo la cartella `sito-cyber` nell'area di caricamento.
In pochi secondi il sito online è aggiornato. In alternativa, la guida `GUIDA-COMANDI.md`
spiega la pubblicazione con GitHub Pages (utile se vuoi anche il codice online).

---

## 3. I contenuti: cosa c'è e cosa manca

Tutto ciò che è un esempio o un segnaposto si modifica dalla scheda corrispondente
dell'editor. In ordine di importanza:

| Dove | Cosa scrivere | Stato |
| --- | --- | --- |
| **Profilo** | Finestra S-01 Percorso di studi; S-02 Certificazioni; S-03 Aree di specializzazione | vuote (segnaposto) |
| **Progetti** | Le schede P-xx si creano dall'editor con «Aggiungi un nuovo progetto»: area, stato, titolo, descrizione, tag, categoria e anno | nessuna scheda (c'è il riquadro «Work in progress») |
| **Formazione** | I 4 percorsi T-01…T-04, i passi del metodo, i destinatari | testo di esempio |
| **Attività operative** | I 4 servizi, le 5 fasi, le regole di ingaggio | testo di esempio |
| **Università** | Le collaborazioni reali (ateneo, attività, anno) al posto delle tre righe segnaposto | da compilare |
| **Note** | La prima nota «Come ho fatto CASPA»: otto paragrafi e il riquadro «In sintesi» | pronta |
| **Contatti** | Email già impostata (`tonicapo@hotmail.com`) e GitHub già collegato (`github.com/tonicapo67`); LinkedIn non configurato; tempi di risposta | quasi pronto |
| **Menu e piè di pagina** | Voci del menu, testi del piè di pagina, copyright | pronto |

Consiglio: comincia da **Profilo** (le tre finestre) e da **due progetti veri**.
Sono le cose che qualcuno guarda per prime. Il resto può restare com'è.

Quando un testo è di esempio e non ti serve più, svuotalo e scrivi il tuo: non ci sono
passaggi obbligati.

---

## 4. Se preferisci che li inserisca io

Mandami in chat i testi come vengono (anche in disordine: percorso di studi, certificazioni,
progetti, collaborazioni). Li inserisco nel sito, ricontrollo italiano e inglese, e ti
restituisco lo ZIP aggiornato: tu lo estrai e lo trascini su Netlify. Zero comandi.

---

## 5. Piccoli problemi e rimedi

| Cosa vedi | Cosa fare |
| --- | --- |
| Dopo Salva, il sito non cambia | Premi `Ctrl+F5` nel browser (ricarica senza memoria) |
| In basso compare un messaggio rosso nell'editor | Chiudi l'editor con Ctrl+C, riaprilo e riprova: non è stato salvato nulla |
| `python3 modifica.py` dice "No such file" | Sei nella cartella sbagliata: `cd ~/Documents/sito-cyber` |
| Il sito si apre senza grafica, solo testo | Stai aprendo un `index.html` fuori dalla cartella: usa quello dentro `sito-cyber` |
| Il sito online non si aggiorna | Netlify impiega qualche secondo; ricarica con `Ctrl+F5` |
| Hai sbagliato un testo | Rifai la modifica nell'editor e premi di nuovo Salva |

---

*Questo foglio basta per partire. Il resto (Git, GitHub Pages, dominio personalizzato,
modifiche alla grafica) è raccontato in `GUIDA-COMANDI.md`, nella Parte 2 e nel Metodo avanzato.*
