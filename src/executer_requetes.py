"""Exécute toutes les requêtes du dossier sql/ sur data/donateurs.db et enregistre les résultats.

- les fichiers qui créent une vue (CREATE VIEW) sont exécutés tels quels ;
- les autres sont des SELECT : leur résultat part dans resultats/<nom>.csv.
"""
import csv
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
SQL = RACINE / "sql"
SORTIE = RACINE / "resultats"


def main(apercu=True):
    SORTIE.mkdir(exist_ok=True)
    con = sqlite3.connect(RACINE / "data" / "donateurs.db")
    for f in sorted(SQL.glob("*.sql")):
        if f.name.startswith("00_"):
            continue
        texte = f.read_text(encoding="utf-8")
        if "CREATE VIEW" in texte:
            con.executescript(texte)
            print(f"vue créée      {f.name}")
            continue
        cur = con.execute(texte)
        cols = [c[0] for c in cur.description]
        lignes = cur.fetchall()
        with open(SORTIE / f"{f.stem}.csv", "w", newline="", encoding="utf-8") as out:
            w = csv.writer(out)
            w.writerow(cols)
            w.writerows(lignes)
        print(f"{len(lignes):>6} lignes   {f.name}")
        if apercu and len(lignes) <= 40:
            print("        " + " | ".join(cols))
            for l in lignes:
                print("        " + " | ".join(str(x) for x in l))
    con.close()


if __name__ == "__main__":
    main(apercu="--silence" not in sys.argv)
