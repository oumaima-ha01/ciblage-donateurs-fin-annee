"""Génère une base donateurs FICTIVE pour tester le ciblage de la campagne de fin d'année.

Aucune donnée réelle : les noms, montants et comportements sont tirés au hasard
(graine fixe, donc le résultat est identique à chaque exécution).

Sortie : data/*.csv et data/donateurs.db (SQLite).
"""
import csv
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

import numpy as np

GRAINE = 2026
DATE_ARRETE = date(2026, 11, 30)          # photo de la base avant la campagne de décembre
N_DONATEURS = 12_000
RACINE = Path(__file__).resolve().parents[1]
DATA = RACINE / "data"

rng = np.random.default_rng(GRAINE)
random.seed(GRAINE)

PRENOMS_F = ["Marie", "Anne", "Catherine", "Isabelle", "Sophie", "Claire", "Christine", "Françoise", "Monique",
             "Nathalie", "Hélène", "Élisabeth", "Brigitte", "Sylvie", "Agnès", "Camille", "Julie", "Laure",
             "Bénédicte", "Odile", "Geneviève", "Chantal", "Martine", "Emma", "Léa", "Inès", "Sarah", "Aurélie"]
PRENOMS_H = ["Jean", "Pierre", "Michel", "Philippe", "Alain", "Bernard", "François", "Jacques", "Patrick",
             "Hubert", "Bertrand", "Olivier", "Thierry", "Xavier", "Dominique", "Henri", "Louis", "Paul",
             "Nicolas", "Thomas", "Antoine", "Hugo", "Yanis", "Karim", "Mathieu", "Vincent", "Benoît", "Arnaud"]
NOMS = ["Martin", "Bernard", "Dubois", "Thomas", "Robert", "Richard", "Petit", "Durand", "Leroy", "Moreau",
        "Simon", "Laurent", "Lefebvre", "Michel", "Garcia", "David", "Bertrand", "Roux", "Vincent", "Fournier",
        "Morel", "Girard", "André", "Lefèvre", "Mercier", "Dupont", "Lambert", "Bonnet", "François", "Martinez",
        "Legrand", "Garnier", "Faure", "Rousseau", "Blanc", "Guérin", "Muller", "Henry", "Roussel", "Nicolas",
        "Perrin", "Morin", "Mathieu", "Clément", "Gauthier", "Dumont", "Lopez", "Fontaine", "Chevalier", "Robin",
        "Masson", "Sanchez", "Gérard", "Nguyen", "Boyer", "Denis", "Lemaire", "Duval", "Joly", "Gautier",
        "Roger", "Roche", "Roy", "Noël", "Meyer", "Lucas", "Meunier", "Jean", "Perez", "Marchand", "Dufour",
        "Blanchard", "Marie", "Barbier", "Brun", "Dumas", "Brunet", "Schmitt", "Leroux", "Colin", "Fernandez",
        "Pierre", "Renard", "Arnaud", "Rolland", "Caron", "Aubert", "Giraud", "Leclerc", "Vidal", "Bourgeois"]
DEPTS = ["75", "92", "78", "69", "13", "33", "59", "44", "31", "67", "35", "06", "94", "91", "95", "77", "34",
         "38", "49", "29", "56", "64", "74", "21", "51", "37", "45", "57", "14", "76"]
POIDS_DEPTS = np.array([12, 9, 7, 6, 5, 5, 5, 4, 4, 3, 3, 3, 3, 3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2], float)
DOMAINES = ["gmail.com", "orange.fr", "free.fr", "wanadoo.fr", "laposte.net", "sfr.fr", "hotmail.fr", "yahoo.fr"]

# Profils de comportement (cachés : la segmentation doit les retrouver à partir des dons)
PROFILS = {
    #  part, départ/an, prob. réponse courrier, montant médian, dispersion
    "regulier":    (0.090, 0.10, 0.03, 20, 0.0),
    "grand":       (0.025, 0.10, 0.20, 450, 0.7),
    "ifi":         (0.015, 0.14, 0.10, 150, 0.5),
    "fidele":      (0.220, 0.11, 0.17, 50, 0.45),
    "occasionnel": (0.400, 0.30, 0.065, 35, 0.5),
    "unique":      (0.250, 1.00, 0.0, 30, 0.5),
}
PALIERS = np.array([5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 75, 80, 90, 100, 120, 150, 180, 200, 250,
                    300, 350, 400, 500, 600, 750, 800, 1000, 1200, 1500, 2000, 2500, 3000, 4000, 5000, 6000,
                    7500, 10000, 12000, 15000, 20000])


def arrondi(m):
    """Les donateurs donnent des montants ronds."""
    return int(PALIERS[np.abs(PALIERS - m).argmin()])


def jour(d0, d1):
    return d0 + timedelta(days=int(rng.integers(0, max(1, (d1 - d0).days))))


# --- Campagnes : historique 2019 → 2026 ----------------------------------------------------------
# (code, libellé, mois, jour, canal, coût unitaire en euros, coefficient de saison, cible)
MODELE = [
    ("JA", "Vœux et nouvelles de l'année", 1, 14, "courrier", 0.85, 0.9, "tous"),
    ("PR", "Appel de printemps", 3, 18, "courrier", 0.85, 1.0, "tous"),
    ("IF", "Appel IFI", 4, 28, "courrier", 1.40, 1.0, "ifi"),
    ("ET", "Lettre d'été", 6, 12, "email", 0.01, 0.7, "email"),
    ("RE", "Appel de rentrée", 9, 16, "courrier", 0.85, 1.0, "tous"),
    ("FA", "Fin d'année, courrier", 11, 20, "courrier", 0.95, 1.7, "tous"),
    ("FE", "Fin d'année, email", 12, 12, "email", 0.01, 1.6, "email"),
    ("FR", "Relance du 31 décembre", 12, 29, "email", 0.01, 2.4, "email"),
]
CAMPAGNES = []
for an in range(2019, 2027):
    for code, lib, m, j, canal, cout, saison, cible in MODELE:
        d = date(an, m, j)
        if d > DATE_ARRETE:
            continue
        CAMPAGNES.append(dict(id_campagne=f"{code}{an % 100:02d}", libelle=f"{lib} {an}", date_envoi=d,
                              canal=canal, cout_unitaire=cout, saison=saison, cible=cible))


def main():
    DATA.mkdir(exist_ok=True)
    noms_profils = list(PROFILS)
    parts = np.array([PROFILS[p][0] for p in noms_profils])
    profils = rng.choice(noms_profils, size=N_DONATEURS, p=parts / parts.sum())

    # Recrutement : plus de nouveaux donateurs les dernières années
    annees = np.arange(2016, 2027)
    poids = np.linspace(0.6, 1.3, len(annees))
    an_recrut = rng.choice(annees, size=N_DONATEURS, p=poids / poids.sum())

    donateurs, dons, solli, temoins = [], [], [], []
    id_don = 0

    def ajoute_don(idd, d, montant, canal, type_don, camp=None):
        nonlocal id_don
        id_don += 1
        dons.append(dict(id_don=f"G{id_don:07d}", id_donateur=idd, date_don=d.isoformat(), montant=montant,
                         canal=canal, type_don=type_don, id_campagne=camp or ""))

    etat = []  # informations cachées par donateur, utiles à la simulation
    for i in range(N_DONATEURS):
        idd = f"D{i + 1:06d}"
        prof = profils[i]
        part, depart, p_rep, med, disp = PROFILS[prof]
        an = int(an_recrut[i])
        fin_an = date(an, 12, 31) if an < 2026 else DATE_ARRETE - timedelta(days=5)
        d1 = jour(date(an, 1, 1), fin_an)
        # Durée de vie du lien avec la fondation
        if prof == "unique":
            fin = d1
        else:
            annees_vie = rng.geometric(depart)
            fin = d1 + timedelta(days=int(365 * annees_vie - rng.integers(0, 300)))
        femme = rng.random() < 0.58
        prenom = random.choice(PRENOMS_F if femme else PRENOMS_H)
        nom = random.choice(NOMS)
        age_base = {"regulier": 52, "grand": 68, "ifi": 70, "fidele": 66, "occasionnel": 58, "unique": 50}[prof]
        naissance = int(np.clip(rng.normal(1990 - age_base + 36, 11), 1928, 2004))
        dep = rng.choice(DEPTS, p=POIDS_DEPTS / POIDS_DEPTS.sum())
        cp = f"{dep}{rng.integers(0, 999):03d}"
        canal_recr = {"regulier": ["face-à-face", "web", "téléphone"],
                      "grand": ["courrier", "web", "événement"],
                      "ifi": ["courrier", "web"]}.get(prof, ["courrier", "web", "courrier", "web", "événement"])
        canal_recr = random.choice(canal_recr)
        a_email = rng.random() < (0.85 if canal_recr in ("web", "face-à-face") else 0.45)
        email = f"{prenom}.{nom}{rng.integers(1, 99)}@{random.choice(DOMAINES)}".lower() if a_email else ""
        email = (email.replace("é", "e").replace("è", "e").replace("ë", "e").replace("ç", "c")
                 .replace("ô", "o").replace("î", "i").replace("ï", "i").replace(" ", ""))
        donateurs.append(dict(
            id_donateur=idd, civilite="Mme" if femme else "M.", prenom=prenom, nom=nom,
            annee_naissance=naissance, code_postal=cp, email=email,
            optin_email=int(bool(email) and rng.random() < 0.8), optin_sms=int(rng.random() < 0.25),
            npai=0, decede=0, stop_sollicitation=0, canal_recrutement=canal_recr, date_creation=d1.isoformat()))
        base = arrondi(rng.lognormal(np.log(med), disp)) if disp else int(rng.choice([10, 15, 20, 25, 30]))
        etat.append(dict(id=idd, prof=prof, d1=d1, fin=fin, p_rep=p_rep, base=base, email=bool(email)))

        # Premier don
        canal1 = {"face-à-face": "prélèvement", "téléphone": "téléphone", "événement": "web"}.get(canal_recr, canal_recr)
        if prof == "regulier":
            m = d1
            while m <= min(fin, DATE_ARRETE):
                ajoute_don(idd, m, base, "prélèvement", "régulier")
                m = date(m.year + (m.month == 12), m.month % 12 + 1, min(m.day, 28))
        else:
            ajoute_don(idd, d1, base if prof != "ifi" else arrondi(base * 1.5), canal1, "ponctuel")

    # Sollicitations et réponses
    dernier_don = {e["id"]: e["d1"] for e in etat}
    for c in CAMPAGNES:
        d = c["date_envoi"]
        temoin = c["id_campagne"] == "FA25"      # groupe témoin de 10 % sur le courrier de décembre 2025
        for e in etat:
            if e["d1"] >= d or e["prof"] == "regulier" and c["canal"] == "courrier" and c["cible"] != "tous":
                continue
            mois_sans_don = (d - dernier_don[e["id"]]).days / 30.4
            if c["cible"] == "ifi" and e["prof"] not in ("ifi", "grand", "fidele"):
                continue
            if c["canal"] == "courrier" and mois_sans_don > 48:
                continue
            if c["canal"] == "email" and not e["email"]:
                continue
            est_temoin = temoin and rng.random() < 0.10
            if est_temoin:
                temoins.append(dict(id_campagne=c["id_campagne"], id_donateur=e["id"]))
            else:
                solli.append(dict(id_campagne=c["id_campagne"], id_donateur=e["id"]))
            # Probabilité de répondre
            actif = d <= e["fin"]
            p = e["p_rep"] if actif else 0.004
            if e["prof"] == "regulier":
                p = 0.04 if c["id_campagne"].startswith(("FA", "FE", "FR")) else 0.005
            if c["cible"] == "ifi":
                p = (0.55 if actif else 0.05) if e["prof"] == "ifi" else p * 0.5
            p *= c["saison"]
            if c["canal"] == "email":
                p *= 0.22
            if est_temoin:
                p *= 0.38                       # sans courrier, une partie donne quand même (web, habitude)
            if rng.random() < min(p, 0.9):
                dd = d + timedelta(days=int(rng.integers(3, 40)))
                if dd > DATE_ARRETE:
                    continue
                coef = 1.25 if c["id_campagne"][:2] in ("FA", "FE", "FR") else 1.0
                if e["prof"] == "ifi" and c["cible"] == "ifi":
                    montant = arrondi(rng.lognormal(np.log(3000), 0.8))
                    type_don = "IFI"
                else:
                    montant = arrondi(e["base"] * coef * rng.lognormal(0, 0.25))
                    type_don = "ponctuel"
                canal = "web" if (c["canal"] == "email" or rng.random() < 0.22 or est_temoin) else "courrier"
                ajoute_don(e["id"], dd, montant, canal, type_don, None if est_temoin else c["id_campagne"])
                dernier_don[e["id"]] = max(dernier_don[e["id"]], dd)

    # Dons spontanés sur le site (surtout en décembre)
    for e in etat:
        if e["prof"] in ("regulier", "unique"):
            continue
        d = max(e["d1"] + timedelta(days=30), date(2019, 1, 1))
        while d <= min(e["fin"], DATE_ARRETE):
            p = 0.035 if d.month == 12 else 0.004
            if rng.random() < p:
                ajoute_don(e["id"], d, arrondi(e["base"] * rng.lognormal(0, 0.3)), "web", "ponctuel")
            d += timedelta(days=30)

    # --- Défauts de qualité volontaires (pour les contrôles SQL) ----------------------------------
    n = len(donateurs)
    for k in rng.choice(n, size=int(n * 0.04), replace=False):
        donateurs[k]["npai"] = 1
    for k in rng.choice(n, size=int(n * 0.006), replace=False):
        donateurs[k]["decede"] = 1
    for k in rng.choice(n, size=int(n * 0.015), replace=False):
        donateurs[k]["stop_sollicitation"] = 1
    avec_email = [k for k, d in enumerate(donateurs) if d["email"]]
    for k in rng.choice(avec_email, size=int(len(avec_email) * 0.03), replace=False):
        e = donateurs[k]["email"]
        donateurs[k]["email"] = random.choice([e.replace("@", ""), e.replace("gmail", "gmial"),
                                               e.replace(".fr", ".fr."), e.split("@")[0] + "@"])
    for k in rng.choice(n, size=int(n * 0.02), replace=False):
        donateurs[k]["code_postal"] = ""
    # Doublons : la même personne saisie deux fois
    for k in rng.choice(n, size=int(n * 0.012), replace=False):
        d = dict(donateurs[k])
        d["id_donateur"] = f"D{len(donateurs) + 1:06d}"
        d["email"] = d["email"].upper() if d["email"] and rng.random() < 0.5 else d["email"]
        d["date_creation"] = (date.fromisoformat(d["date_creation"]) + timedelta(days=int(rng.integers(30, 900)))).isoformat()
        if date.fromisoformat(d["date_creation"]) > DATE_ARRETE:
            d["date_creation"] = DATE_ARRETE.isoformat()
        donateurs.append(d)
        ajoute_don(d["id_donateur"], date.fromisoformat(d["date_creation"]), arrondi(rng.lognormal(np.log(40), 0.4)),
                   "web", "ponctuel")
    for k in rng.choice(len(dons), size=9, replace=False):
        dons[k]["montant"] = random.choice([0, -50, -20])
    for k in rng.choice(len(dons), size=6, replace=False):
        dons[k]["date_don"] = (DATE_ARRETE + timedelta(days=int(rng.integers(40, 400)))).isoformat()

    dons.sort(key=lambda g: (g["date_don"], g["id_donateur"]))
    for k, g in enumerate(dons):
        g["id_don"] = f"G{k + 1:07d}"

    camp_rows = [dict(id_campagne=c["id_campagne"], libelle=c["libelle"], date_envoi=c["date_envoi"].isoformat(),
                      canal=c["canal"], cout_unitaire=c["cout_unitaire"]) for c in CAMPAGNES]

    tables = {"donateurs": donateurs, "dons": dons, "campagnes": camp_rows,
              "sollicitations": solli, "temoins": temoins}
    for nom, rows in tables.items():
        with open(DATA / f"{nom}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

    db = DATA / "donateurs.db"
    db.unlink(missing_ok=True)
    con = sqlite3.connect(db)
    con.executescript((RACINE / "sql" / "00_schema.sql").read_text(encoding="utf-8"))
    for nom, rows in tables.items():
        cols = list(rows[0])
        con.executemany(f"INSERT INTO {nom} ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
                        [tuple(r[c] if r[c] != "" else None for c in cols) for r in rows])
    con.commit()
    con.close()
    print({k: len(v) for k, v in tables.items()})


if __name__ == "__main__":
    main()
