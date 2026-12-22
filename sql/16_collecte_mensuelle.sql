-- Collecte par mois et par type de don, sur les 24 derniers mois.
SELECT
    substr(date_don, 1, 7)                                                  AS mois,
    ROUND(SUM(CASE WHEN type_don = 'ponctuel' THEN montant ELSE 0 END))     AS ponctuel,
    ROUND(SUM(CASE WHEN type_don = 'régulier' THEN montant ELSE 0 END))     AS regulier,
    ROUND(SUM(CASE WHEN type_don = 'IFI' THEN montant ELSE 0 END))          AS ifi
FROM dons
WHERE montant > 0 AND date_don > '2024-11-30' AND date_don <= '2026-11-30'
GROUP BY mois
ORDER BY mois;
