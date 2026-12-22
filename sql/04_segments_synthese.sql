-- Poids de chaque segment : nombre de donateurs et part de la collecte des 12 derniers mois.
WITH s AS (SELECT * FROM v_segments WHERE est_doublon = 0)
SELECT
    segment,
    COUNT(*)                                                         AS donateurs,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1)               AS part_donateurs_pct,
    ROUND(SUM(montant_12m))                                          AS collecte_12m,
    ROUND(SUM(montant_12m) * 100.0 / SUM(SUM(montant_12m)) OVER (), 1) AS part_collecte_pct,
    ROUND(AVG(montant_dernier_ponctuel))                             AS dernier_don_moyen,
    ROUND(AVG(mois_sans_don), 1)                                     AS mois_sans_don_moyen
FROM s
GROUP BY segment
ORDER BY CASE segment
    WHEN 'Grands donateurs' THEN 1 WHEN 'Réguliers' THEN 2 WHEN 'Fidèles' THEN 3 WHEN 'Nouveaux' THEN 4
    WHEN 'Occasionnels' THEN 5 WHEN 'À réveiller' THEN 6 WHEN 'Endormis' THEN 7 WHEN 'Perdus' THEN 8 ELSE 9 END;
