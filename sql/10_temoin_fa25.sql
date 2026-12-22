-- Ce que le courrier de décembre 2025 a vraiment apporté : comparaison avec le groupe témoin,
-- tiré au sort et volontairement non sollicité. On compte tous les dons ponctuels du 20/11/2025
-- au 31/01/2026, quel que soit le canal (un témoin peut donner sur le site sans courrier).
WITH groupes AS (
    SELECT id_donateur, 'courrier reçu' AS groupe FROM sollicitations WHERE id_campagne = 'FA25'
    UNION ALL
    SELECT id_donateur, 'témoin' FROM temoins WHERE id_campagne = 'FA25'
),
recence AS (                               -- ancienneté du dernier don au moment de l'envoi
    SELECT id_donateur,
           (julianday('2025-11-20') - julianday(MAX(date_don))) / 30.44 AS mois
    FROM dons WHERE montant > 0 AND date_don < '2025-11-20'
    GROUP BY id_donateur
),
dons_fin AS (
    SELECT id_donateur, SUM(montant) AS montant
    FROM dons
    WHERE montant > 0 AND type_don = 'ponctuel' AND date_don BETWEEN '2025-11-20' AND '2026-01-31'
    GROUP BY id_donateur
),
t AS (
    SELECT g.groupe,
           CASE WHEN r.mois <= 12 THEN '1. moins de 12 mois' WHEN r.mois <= 24 THEN '2. 13 à 24 mois'
                ELSE '3. plus de 24 mois' END AS dernier_don,
           d.montant
    FROM groupes g
    JOIN recence r USING (id_donateur)
    LEFT JOIN dons_fin d USING (id_donateur)
)
SELECT
    dernier_don, groupe,
    COUNT(*)                                            AS donateurs,
    SUM(montant IS NOT NULL)                            AS ont_donne,
    ROUND(SUM(montant IS NOT NULL) * 100.0 / COUNT(*), 1) AS taux_don_pct,
    ROUND(COALESCE(SUM(montant), 0) * 1.0 / COUNT(*), 2)  AS collecte_par_donateur
FROM t
GROUP BY dernier_don, groupe
ORDER BY dernier_don, groupe;
