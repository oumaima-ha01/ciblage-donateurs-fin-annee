-- Chiffres clés de la collecte par année.
-- On écarte les dons à 0 ou négatifs (annulations) et les dates dans le futur (erreurs de saisie).
WITH p AS (SELECT date('2026-11-30') AS arrete),
d AS (
    SELECT dons.* FROM dons, p
    WHERE montant > 0 AND date_don <= p.arrete
)
SELECT
    substr(date_don, 1, 4)                                        AS annee,
    COUNT(*)                                                      AS nb_dons,
    COUNT(DISTINCT id_donateur)                                   AS donateurs_actifs,
    ROUND(SUM(montant))                                           AS collecte,
    ROUND(SUM(CASE WHEN type_don = 'régulier' THEN montant END))  AS dont_prelevements,
    ROUND(SUM(CASE WHEN type_don = 'IFI' THEN montant END))       AS dont_ifi,
    ROUND(SUM(CASE WHEN substr(date_don, 6, 2) = '12' THEN montant END) * 100.0 / SUM(montant), 1)
                                                                  AS part_decembre_pct,
    ROUND(AVG(CASE WHEN type_don = 'ponctuel' THEN montant END), 1) AS don_ponctuel_moyen
FROM d
WHERE date_don >= '2019-01-01'
GROUP BY annee
ORDER BY annee;
