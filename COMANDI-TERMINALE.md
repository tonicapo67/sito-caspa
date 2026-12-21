# CASPA — Comandi da terminale (Linux Lite)

Tutti i comandi si copiano e si incollano nel Terminale con **Ctrl+Shift+V**
(nel terminale l'incolla è Ctrl+Shift+V, non Ctrl+V).
`$HOME` vale `/home/thunder`: scrivendolo così non serve digitare la tilde.
Non usare `sudo` tranne dove è scritto.

---

## Fase 0 — Svuotare Download

```bash
cd "$HOME/Downloads"
ls -A
find "$HOME/Downloads" -mindepth 1 -maxdepth 1 -exec rm -rf -- {} +
ls -A
```

- Il primo `ls -A` mostra cosa c'è adesso.
- Il comando `find ...` cancella **tutto** il contenuto di Download (file, cartelle,
  file nascosti). È definitivo: non passa dal cestino.
- L'ultimo `ls -A` non deve mostrare nulla: la cartella è vuota.

Se preferisci poter recuperare i file, usa il mouse: apri Download, `Ctrl+A`, `Canc`.

---

## Fase 1 — Cartella di lavoro pulita

1. Scarica dalla chat il file **`sito-cyber.zip`** (Firefox lo mette in Download;
   la cartella è vuota, quindi il nome sarà esattamente `sito-cyber.zip`).
2. Nel Terminale:

```bash
cd "$HOME/Downloads"
unzip -o sito-cyber.zip
rm -rf "$HOME/Documents/sito-cyber"
mv "$HOME/Downloads/sito-cyber" "$HOME/Documents/"
cd "$HOME/Documents/sito-cyber"
ls
xdg-open index.html
```

- `unzip` crea `Download/sito-cyber`.
- `rm -rf` elimina la vecchia copia in Documenti (compresi i testi di prova).
- `mv` porta la copia nuova in `Documenti/sito-cyber`.
- `ls` deve mostrare: `assets contact.html GUIDA-COMANDI.md index.html INIZIA-QUI.md
  modifica.py operations.html projects.html README.md training.html university.html`.
- `xdg-open` apre Firefox sulla home di CASPA.

---

## Fase 2 — Pubblicare online (GitHub Pages, da terminale)

Serve un account GitHub gratuito (https://github.com/signup) e la connessione a internet.

```bash
sudo apt update
sudo apt install -y git gh
```

```bash
git config --global user.name "CASPA"
git config --global user.email "tonicapo@hotmail.com"
cd "$HOME/Documents/sito-cyber"
git init
git add .
git commit -m "Prima versione CASPA"
git branch -M main
```

Accesso a GitHub (si apre il browser; scegli GitHub.com → HTTPS → Login with a web browser,
copia il codice che compare e incollalo nella pagina, autorizza):

```bash
gh auth login --hostname github.com --git-protocol https --web
```

Creazione del repository e invio del sito:

```bash
gh repo create sito-caspa --public --source=. --remote=origin --push
```

Attivazione di GitHub Pages e indirizzo del sito:

```bash
gh api --method POST repos/{owner}/{repo}/pages -f "source[branch]=main" -f "source[path]=/"
gh api repos/{owner}/{repo}/pages --jq .html_url
```

L'ultimo comando stampa l'indirizzo del sito (per esempio
`https://tuonome.github.io/sito-caspa/`). Dopo 1–2 minuti è online;
ricarica con `Ctrl+F5` se non lo vedi subito.

> Nota: l'email nei commit è pubblica su GitHub. Se preferisci non mostrarla, prima di
> `git commit` usa l'indirizzo `TUONOME@users.noreply.github.com`.

---

## Fase 3 — Modificare i testi

```bash
cd "$HOME/Documents/sito-cyber"
python3 modifica.py
```

Si apre Firefox con l'editor: scegli la scheda, scrivi IT e EN, premi **Salva modifiche**,
poi `F5` sulla pagina del sito. Per spegnere l'editor: `Ctrl+C` nel Terminale.

---

## Fase 4 — Aggiornare il sito online

Dopo aver salvato le modifiche con l'editor:

```bash
cd "$HOME/Documents/sito-cyber"
git add .
git commit -m "Aggiornamento testi"
git push
```

Dopo 1–2 minuti il sito online è aggiornato (`Ctrl+F5` nel browser).

---

## Se qualcosa non va

| Messaggio | Rimedio |
| --- | --- |
| `python3: can't open file ... modifica.py` | Sei nella cartella sbagliata: `cd "$HOME/Documents/sito-cyber"` |
| `unzip: cannot find ... sito-cyber.zip` | Lo ZIP non è in Download: riscaricalo dalla chat e ripeti la Fase 1 |
| `gh: command not found` | `sudo apt install -y gh` (se non c'è nel deposito, chiedi il comando per aggiungerlo) |
| `git: command not found` | `sudo apt install -y git` |
| `git commit` chiede nome/email | Rifai i due `git config` della Fase 2 |
| `gh repo create` dice che il nome esiste già | Usa un altro nome, per esempio `sito-caspa-2` |
| Il sito online non cambia | Aspetta un minuto, poi `Ctrl+F5` |
