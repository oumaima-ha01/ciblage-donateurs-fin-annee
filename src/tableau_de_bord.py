"""Construit la maquette du tableau de bord (3 pages, comme un rapport Power BI) à partir de resultats/*.csv.

Sortie : tableau-de-bord/index.html, une page HTML autonome (graphiques en SVG, aucune bibliothèque).
Lancer d'abord src/executer_requetes.py.
"""
import csv
import html
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
RES = RACINE / "resultats"
SORTIE = RACINE / "tableau-de-bord" / "index.html"

ROUGE, ENCRE, GRIS, CLAIR, ROSE = "#C8102E", "#1F2340", "#5A5F7A", "#EEF0F4", "#F0A9B4"
NB = "\u00a0"


def lire(nom):
    with open(RES / f"{nom}.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def n(x, dec=0):
    """Nombre au format français, espace insécable pour les milliers."""
    v = float(x)
    s = f"{v:,.{dec}f}".replace(",", NB).replace(".", ",")
    return s


def e(t):
    return html.escape(str(t))


# --- Graphiques SVG ---------------------------------------------------------------------------------
def barres_empilees(etiquettes, series, w, h, couleurs, noms, pas_etiquette=1):
    g, d, b = 44, 10, 26
    total = [sum(s[i] for s in series) for i in range(len(etiquettes))]
    mx = max(total) * 1.1
    bw = (w - g - d) / len(etiquettes)
    out = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(" / ".join(noms))}">']
    for k in range(5):
        y = h - b - (h - b - 8) * k / 4
        out.append(f'<line x1="{g}" x2="{w - d}" y1="{y:.1f}" y2="{y:.1f}" stroke="#E3E5EC"/>')
        out.append(f'<text x="{g - 6}" y="{y + 4:.1f}" font-size="10" text-anchor="end" fill="{GRIS}">{n(mx * k / 4 / 1000)}{NB}k</text>')
    for i, lab in enumerate(etiquettes):
        x = g + i * bw + bw * 0.15
        y = h - b
        for s, c in zip(series, couleurs):
            hh = (h - b - 8) * s[i] / mx
            y -= hh
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw * 0.7:.1f}" height="{hh:.1f}" fill="{c}"/>')
        if i % pas_etiquette == 0:
            out.append(f'<text x="{x + bw * 0.35:.1f}" y="{h - 8}" font-size="10" text-anchor="middle" fill="{GRIS}">{e(lab)}</text>')
    out.append("</svg>")
    return "".join(out)


def courbes(xs, series, w, h, couleurs, noms):
    g, d, b = 52, 70, 26
    mx = max(max(s) for s in series) * 1.08
    sx = lambda x: g + (w - g - d) * x / max(xs)
    sy = lambda y: h - b - (h - b - 8) * y / mx
    out = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(" / ".join(noms))}">']
    for k in range(5):
        y = sy(mx * k / 4)
        out.append(f'<line x1="{g}" x2="{w - d}" y1="{y:.1f}" y2="{y:.1f}" stroke="#E3E5EC"/>')
        out.append(f'<text x="{g - 6}" y="{y + 4:.1f}" font-size="10" text-anchor="end" fill="{GRIS}">{n(mx * k / 4 / 1000)}{NB}k{NB}€</text>')
    for j in range(0, max(xs) + 1, 10):
        out.append(f'<text x="{sx(j):.1f}" y="{h - 8}" font-size="10" text-anchor="middle" fill="{GRIS}">J+{j}</text>')
    for s, c, nom in zip(series, couleurs, noms):
        pts = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in zip(xs, s))
        out.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="2.5"/>')
        out.append(f'<text x="{sx(xs[-1]) + 6:.1f}" y="{sy(s[-1]) + 4:.1f}" font-size="11" font-weight="700" fill="{c}">{e(nom)}</text>')
    out.append("</svg>")
    return "".join(out)


def barres_h(lignes, w, couleur, fmt):
    mx = max(v for _, v in lignes) or 1
    out = []
    for lab, v in lignes:
        out.append(
            f'<div class="bh"><span class="bh-l">{e(lab)}</span>'
            f'<span class="bh-b"><span style="width:{v / mx * 100:.1f}%;background:{couleur}"></span></span>'
            f'<span class="bh-v">{fmt(v)}</span></div>')
    return f'<div style="width:{w}px">{"".join(out)}</div>'


# --- Pages -----------------------------------------------------------------------------------------
def page_ensemble():
    k = lire("15_kpis_12_mois")[0]
    mois = lire("16_collecte_mensuelle")
    noms_mois = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
    labs = [noms_mois[int(m["mois"][5:7]) - 1] + (" " + m["mois"][2:4] if m["mois"][5:7] == "01" else "") for m in mois]
    graph_mois = barres_empilees(
        labs, [[float(m["ponctuel"]) for m in mois], [float(m["regulier"]) for m in mois], [float(m["ifi"]) for m in mois]],
        640, 300, [ROUGE, ENCRE, ROSE], ["ponctuel", "régulier", "IFI"], pas_etiquette=2)
    an = [a for a in lire("01_kpis_collecte") if a["annee"] < "2026"]
    graph_an = barres_h([(a["annee"], float(a["collecte"])) for a in an], 330, ENCRE, lambda v: f"{n(v / 1000)}{NB}k€")
    perf25 = [p for p in lire("09_performance_campagnes") if p["id_campagne"].endswith("25")]
    graph_rep = barres_h([(p["libelle"].replace(" 2025", ""), float(p["taux_reponse_pct"])) for p in perf25], 1030, ROUGE,
                         lambda v: f"{n(v, 2)}{NB}%")
    coh = lire("12_cohortes")[:-1]
    graph_coh = barres_h([(c["cohorte"], float(c["redon_annee_1_pct"])) for c in coh], 330, ROUGE,
                         lambda v: f"{n(v, 1)}{NB}%")
    return f"""
    <div class="kpis">
      <div class="kpi"><p>Collecte, 12 derniers mois</p><b>{n(k['collecte_12m'])}{NB}€</b></div>
      <div class="kpi"><p>Donateurs actifs</p><b>{n(k['donateurs_actifs_12m'])}</b></div>
      <div class="kpi"><p>Don ponctuel moyen</p><b>{n(k['don_ponctuel_moyen'], 1)}{NB}€</b></div>
      <div class="kpi"><p>Ont redonné cette année</p><b>{n(k['taux_fidelisation_pct'], 1)}{NB}%</b></div>
    </div>
    <div class="row">
      <div class="card" style="flex:0 0 680px"><h3>Collecte par mois et par type de don</h3>
        <div class="leg"><span><i style="background:{ROUGE}"></i>ponctuel</span><span><i style="background:{ENCRE}"></i>prélèvement</span><span><i style="background:{ROSE}"></i>IFI</span></div>
        {graph_mois}<p class="note">Mai : la campagne IFI. Décembre : la fin d'année.</p></div>
      <div class="col">
        <div class="card"><h3>Collecte par année</h3>{graph_an}</div>
        <div class="card"><h3>Nouveaux donateurs qui redonnent l'année suivante</h3>{graph_coh}</div>
      </div>
    </div>
    <div class="card wide"><h3>Taux de réponse de chaque envoi en 2025</h3>{graph_rep}</div>"""


def page_segments():
    grille = {(int(r["score_r"]), int(r["score_f"])): (int(r["donateurs"]), float(r["collecte_12m"])) for r in lire("05_grille_rf")}
    cases = []
    for r in range(5, 0, -1):
        for f in range(1, 6):
            nb, m = grille.get((r, f), (0, 0))
            bg = CLAIR if m == 0 else "#F6CDD4" if m < 25000 else "#E3566B" if m < 50000 else "#C8102E" if m < 100000 else "#8A0B20"
            fg = ENCRE if m < 25000 else "#FFFFFF"
            cases.append(f'<div class="hm" style="background:{bg};color:{fg}"><b>{n(nb)}</b><span>{n(m / 1000)}{NB}k€</span></div>')
    recence = ["3 mois", "6 mois", "1 an", "2 ans", "+ de 2 ans"]
    seg = [s for s in lire("04_segments_synthese") if s["segment"] != "Exclus"]
    lignes = "".join(
        f'<tr><th scope="row">{e(s["segment"])}</th><td class="r">{n(s["donateurs"])}</td>'
        f'<td><span class="mini"><span style="width:{float(s["part_donateurs_pct"]) * 1.6:.0f}px;background:{GRIS}"></span></span>{n(s["part_donateurs_pct"], 1)}{NB}%</td>'
        f'<td><span class="mini"><span style="width:{float(s["part_collecte_pct"]) * 1.6:.0f}px;background:{ROUGE}"></span></span>{n(s["part_collecte_pct"], 1)}{NB}%</td>'
        f'<td class="r">{n(s["dernier_don_moyen"])}{NB}€</td></tr>' for s in seg)
    qual = "".join(f'<div><b>{n(q["nombre"])}</b><span>{e(q["controle"])}</span></div>' for q in lire("13_qualite"))
    return f"""
    <div class="row">
      <div class="card" style="flex:0 0 430px"><h3>Récence × fréquence : donateurs et collecte 12 mois</h3>
        <div class="hmw"><div class="hmy">{''.join(f'<span>{x}</span>' for x in recence)}</div>
          <div class="hmg">{''.join(cases)}</div></div>
        <div class="hmx"><span>1 don</span><span>2</span><span>3-4</span><span>5-8</span><span>9 et +</span></div>
        <p class="note">Ligne : dernier don il y a… Colonne : nombre de dons sur 3 ans. Plus la case est foncée, plus elle a rapporté.</p></div>
      <div class="card" style="flex:1"><h3>Poids de chaque segment</h3>
        <table class="t"><thead><tr><th scope="col" style="width:24%">Segment</th><th scope="col" style="width:14%" class="r">Donateurs</th><th scope="col" style="width:24%">Part du fichier</th><th scope="col" style="width:24%">Part de la collecte</th><th scope="col" style="width:14%" class="r">Dernier don</th></tr></thead>
        <tbody>{lignes}</tbody></table></div>
    </div>
    <div class="card"><h3>Qualité de la base avant extraction</h3><div class="qual">{qual}</div></div>"""


def page_fin_annee():
    s = lire("14_suivi_fin_annee")
    xs = [int(r["jour"]) for r in s]
    graph = courbes(xs, [[float(r["cumul_2024"]) for r in s], [float(r["cumul_2025"]) for r in s]], 600, 270,
                    [GRIS, ROUGE], ["2024", "2025"])
    perf = [p for p in lire("09_performance_campagnes") if p["id_campagne"][:2] in ("FA", "FE", "FR") and p["id_campagne"][2:] in ("24", "25")]
    lignes = "".join(
        f'<tr><th scope="row">{e(p["libelle"])}</th><td class="r">{n(p["envois"])}</td><td class="r">{n(p["taux_reponse_pct"], 2)}{NB}%</td>'
        f'<td class="r">{n(p["collecte"])}{NB}€</td><td class="r">{n(p["euros_collectes_par_euro_depense"], 1)}{NB}€</td></tr>' for p in perf)
    tem = lire("10_temoin_fa25")
    blocs = []
    for tr in ("1. moins de 12 mois", "2. 13 à 24 mois", "3. plus de 24 mois"):
        a = next(t for t in tem if t["dernier_don"] == tr and t["groupe"] == "courrier reçu")
        b = next(t for t in tem if t["dernier_don"] == tr and t["groupe"] == "témoin")
        mx = 40
        blocs.append(
            f'<div class="tm"><p>{e(tr[3:])}</p>'
            f'<div class="bh"><span class="bh-l">courrier</span><span class="bh-b"><span style="width:{float(a["collecte_par_donateur"]) / mx * 100:.0f}%;background:{ROUGE}"></span></span><span class="bh-v">{n(a["collecte_par_donateur"], 2)}{NB}€</span></div>'
            f'<div class="bh"><span class="bh-l">témoin</span><span class="bh-b"><span style="width:{float(b["collecte_par_donateur"]) / mx * 100:.0f}%;background:{GRIS}"></span></span><span class="bh-v">{n(b["collecte_par_donateur"], 2)}{NB}€</span></div></div>')
    return f"""
    <div class="row">
      <div class="card" style="flex:0 0 640px"><h3>Collecte cumulée depuis le 20 novembre, jour par jour</h3>{graph}
        <p class="note">Dons ponctuels, tous canaux. La courbe du matin, pendant la campagne.</p></div>
      <div class="card" style="flex:1"><h3>Courrier contre témoin, décembre 2025</h3>{''.join(blocs)}
        <p class="note">Dons par donateur du 20/11/2025 au 31/01/2026, selon l'ancienneté du dernier don.</p></div>
    </div>
    <div class="card"><h3>Les trois envois de fin d'année</h3>
      <table class="t compact"><thead><tr><th scope="col" style="width:40%">Campagne</th><th scope="col" style="width:15%" class="r">Envois</th><th scope="col" style="width:15%" class="r">Taux de réponse</th><th scope="col" style="width:15%" class="r">Collecte</th><th scope="col" style="width:15%" class="r">Par euro dépensé</th></tr></thead>
      <tbody>{lignes}</tbody></table></div>"""


CSS = f"""
*{{box-sizing:border-box}}
body{{margin:0;background:#D9DCE5;font-family:'Instrument Sans',system-ui,sans-serif;color:{ENCRE}}}
.page{{width:1123px;height:794px;margin:24px auto;background:#F6F7F9;display:flex;flex-direction:column;overflow:hidden}}
.top{{background:{ENCRE};color:#fff;display:flex;align-items:center;gap:28px;padding:0 24px;height:56px}}
.top h1{{font-size:17px;margin:0;font-weight:700}}
.tabs{{display:flex;gap:4px;height:100%}}
.tabs a{{color:#D5D8E5;text-decoration:none;font-size:13px;display:flex;align-items:center;padding:0 14px;border-bottom:3px solid transparent}}
.tabs a.on{{color:#fff;border-bottom-color:{ROUGE};font-weight:700}}
.top .meta{{margin-left:auto;font-size:11.5px;color:#D5D8E5;text-align:right;line-height:1.4}}
.body{{padding:18px 24px;display:flex;flex-direction:column;gap:14px;flex:1}}
.kpis{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}}
.kpi{{background:#fff;padding:12px 16px;border-top:4px solid {ROUGE}}}
.kpi p{{margin:0;font-size:12px;color:{GRIS}}}
.kpi b{{font-size:28px;letter-spacing:-0.5px}}
.row{{display:flex;gap:14px}}
.col{{display:flex;flex-direction:column;gap:14px;flex:1}}
.card{{background:#fff;padding:12px 16px}}
.card h3{{margin:0 0 8px 0;font-size:13px}}
.note{{margin:6px 0 0 0;font-size:11px;color:{GRIS}}}
.leg{{display:flex;gap:14px;font-size:11px;color:{GRIS};margin-bottom:2px}}
.leg i{{display:inline-block;width:10px;height:10px;margin-right:5px}}
.bh{{display:flex;align-items:center;gap:8px;font-size:11.5px;margin:4px 0}}
.bh-l{{width:76px;color:{GRIS}}}
.wide .bh-l{{width:200px}}
.bh-b{{flex:1;height:14px;background:{CLAIR};display:flex}}
.bh-b span{{display:block;height:100%}}
.bh-v{{width:62px;text-align:right;font-weight:700}}
.hmw{{display:flex;gap:8px}}
.hmy{{display:flex;flex-direction:column;justify-content:space-around;font-size:10.5px;color:{GRIS};width:62px;text-align:right}}
.hmg{{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:4px;flex:1}}
.hm{{height:70px;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:10.5px}}
.hm b{{font-size:16px}}
.hmx{{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:4px;margin-left:70px;font-size:10.5px;color:{GRIS};text-align:center;margin-top:4px}}
.t{{width:100%;border-collapse:separate;border-spacing:0;overflow:clip;font-size:12px}}
.t th,.t td{{white-space:nowrap;padding:12px 8px;border-bottom:1px solid #E3E5EC;text-align:left;font-weight:400}}
.t thead th{{font-weight:700;color:{GRIS};border-bottom:2px solid {ENCRE}}}
.t tbody th{{font-weight:700}}
.t .r{{text-align:right}}
.t.compact th,.t.compact td{{padding:6px 8px}}
.qual{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px 18px}}
.qual div{{border-left:3px solid {ROUGE};padding-left:10px}}
.qual b{{font-size:20px;display:block}}
.qual span{{font-size:11.5px;color:{GRIS}}}
.mini{{display:inline-block;width:82px;margin-right:6px;vertical-align:middle}}
.mini span{{display:block;height:10px}}
.tm{{margin-bottom:10px}}
.tm p{{margin:0 0 2px 0;font-size:12px;font-weight:700}}
.foot{{font-size:10.5px;color:{GRIS};padding:0 24px 10px 24px}}
@page{{size:1123px 794px;margin:0}}
@media print{{body{{background:#fff}}.page{{margin:0;break-after:page}}}}
"""

PAGES = [("Vue d'ensemble", page_ensemble), ("Segments", page_segments), ("Fin d'année", page_fin_annee)]


def construire():
    blocs = []
    for i, (titre, f) in enumerate(PAGES):
        onglets = "".join(f'<a href="#p{j}" class="{"on" if j == i else ""}">{e(t)}</a>' for j, (t, _) in enumerate(PAGES))
        blocs.append(f"""
<section class="page" id="p{i}">
  <header class="top"><h1>Collecte et donateurs</h1><nav class="tabs" aria-label="Pages du rapport">{onglets}</nav>
    <div class="meta">Données arrêtées au 30/11/2026<br>Base fictive de démonstration</div></header>
  <div class="body">{f()}</div>
  <div class="foot">Maquette du rapport Power BI proposé : mêmes pages, mêmes mesures. Chaque visuel est alimenté par une requête du dossier sql/.</div>
</section>""")
    doc = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=1180">
<title>Tableau de bord : collecte et donateurs (maquette)</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;600;700&amp;display=swap">
<style>{CSS}</style></head>
<body>{''.join(blocs)}</body></html>"""
    SORTIE.parent.mkdir(exist_ok=True)
    SORTIE.write_text(doc, encoding="utf-8")
    print(SORTIE)


if __name__ == "__main__":
    construire()
