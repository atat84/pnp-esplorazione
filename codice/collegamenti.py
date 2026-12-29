"""
Controlla che i collegamenti a file dentro i documenti puntino a qualcosa che
esiste davvero. Serve dopo ogni riorganizzazione delle cartelle: e' cosi' che
si erano rotte le due immagini dell'articolo.

Guarda i file .md (collegamenti in stile Markdown) e .html (href e src), e
ignora gli indirizzi web, l'ambiente Python e la cartella privata.

Uso (dalla cartella del progetto):
  .venv\\Scripts\\python codice\\collegamenti.py
Esce con codice 1 se trova un collegamento rotto, cosi' si puo' usare anche
come controllo automatico.
"""

import pathlib
import re
import sys
import urllib.parse

SALTA = {".venv", "privato", "__pycache__", ".git", ".playwright-mcp"}
MODELLI = {
    ".md": [re.compile(r"\]\(([^)]+)\)")],
    ".html": [re.compile(r'(?:href|src)\s*=\s*"([^"]+)"'),
              re.compile(r"(?:href|src)\s*=\s*'([^']+)'")],
}


def esterno(dest):
    # "${...}" e "{{...}}" sono segnaposto riempiti dal programma, non percorsi
    return (dest.startswith(("http://", "https://", "mailto:", "data:", "#"))
            or "${" in dest or "{{" in dest or not dest)


def controlla(radice="."):
    radice = pathlib.Path(radice)
    rotti, validi = [], 0
    for f in sorted(radice.rglob("*")):
        if f.suffix not in MODELLI or SALTA & set(f.parts):
            continue
        testo = f.read_text(encoding="utf-8", errors="replace")
        for modello in MODELLI[f.suffix]:
            for m in modello.finditer(testo):
                dest = urllib.parse.unquote(m.group(1).split("#")[0].split("?")[0].strip())
                if esterno(dest):
                    continue
                if (f.parent / dest).exists():
                    validi += 1
                else:
                    riga = testo[:m.start()].count("\n") + 1
                    rotti.append((f, riga, dest))
    return validi, rotti


def main():
    validi, rotti = controlla(sys.argv[1] if len(sys.argv) > 1 else ".")
    print(f"collegamenti a file controllati: {validi + len(rotti)}, validi: {validi}")
    if not rotti:
        print("nessun collegamento rotto")
        return 0
    print(f"ROTTI: {len(rotti)}")
    for f, riga, dest in rotti:
        print(f"  {f}:{riga}  ->  {dest}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
