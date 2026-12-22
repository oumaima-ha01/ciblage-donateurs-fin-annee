-- Fidélisation : parmi les donateurs recrutés une année donnée, combien redonnent les années suivantes ?
WITH d AS (SELECT * FROM dons WHERE montant > 0 AND date_don <= '2026-11-30'),
premier AS (SELECT id_donateur, MIN(substr(date_don, 1, 4)) AS cohorte FROM d GROUP BY id_donateur),
actif AS (SELECT DISTINCT id_donateur, CAST(substr(date_don, 1, 4) AS INTEGER) AS annee FROM d)
SELECT
    p.cohorte,
    COUNT(DISTINCT p.id_donateur)                                                       AS recrutes,
    ROUND(COUNT(DISTINCT CASE WHEN a.annee = p.cohorte + 1 THEN a.id_donateur END) * 100.0
          / COUNT(DISTINCT p.id_donateur), 1)                                           AS redon_annee_1_pct,
    ROUND(COUNT(DISTINCT CASE WHEN a.annee = p.cohorte + 2 THEN a.id_donateur END) * 100.0
          / COUNT(DISTINCT p.id_donateur), 1)                                           AS redon_annee_2_pct,
    ROUND(COUNT(DISTINCT CASE WHEN a.annee = p.cohorte + 3 THEN a.id_donateur END) * 100.0
          / COUNT(DISTINCT p.id_donateur), 1)                                           AS redon_annee_3_pct
FROM premier p
JOIN actif a USING (id_donateur)
WHERE p.cohorte BETWEEN '2019' AND '2025'
GROUP BY p.cohorte
ORDER BY p.cohorte;
