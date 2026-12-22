-- Suivi jour par jour de la collecte de fin d'année : cumul depuis le 20 novembre, 2025 contre 2024.
-- C'est la courbe qu'on regarde chaque matin pendant la campagne.
WITH j AS (
    SELECT CAST(substr(date_don, 1, 4) AS INTEGER) - (substr(date_don, 6, 2) = '01') AS saison,
           CAST(julianday(date_don) - julianday(
               (CAST(substr(date_don, 1, 4) AS INTEGER) - (substr(date_don, 6, 2) = '01')) || '-11-20') AS INTEGER) AS jour,
           montant
    FROM dons
    WHERE montant > 0 AND type_don = 'ponctuel'
      AND (substr(date_don, 6, 5) >= '11-20' OR substr(date_don, 6, 2) = '01')
)
SELECT jour,
       ROUND(SUM(SUM(CASE WHEN saison = 2024 THEN montant ELSE 0 END)) OVER (ORDER BY jour)) AS cumul_2024,
       ROUND(SUM(SUM(CASE WHEN saison = 2025 THEN montant ELSE 0 END)) OVER (ORDER BY jour)) AS cumul_2025
FROM j
WHERE saison IN (2024, 2025) AND jour BETWEEN 0 AND 72
GROUP BY jour
ORDER BY jour;
