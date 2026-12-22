-- Projection de décembre 2026, à partir de ce que le courrier de décembre 2025 a rapporté.
-- Méthode : en 2025, on calcule la collecte par donateur sollicité et par témoin, dans 9 cases
-- (ancienneté du dernier don × niveau de don sur 36 mois). On applique ensuite ces montants
-- aux courriers 2026 de la même case. « Effet du courrier » = sollicité moins témoin (jamais négatif).
-- C'est une estimation de départ, à recaler avec les vrais historiques de la fondation.
WITH g AS (
    SELECT id_donateur, 1 AS envoye FROM sollicitations WHERE id_campagne = 'FA25'
    UNION ALL SELECT id_donateur, 0 FROM temoins WHERE id_campagne = 'FA25'
),
hist AS (                                   -- situation de chaque donateur la veille de l'envoi 2025
    SELECT id_donateur,
           (julianday('2025-11-20') - julianday(MAX(date_don))) / 30.44 AS mois,
           SUM(CASE WHEN date_don > date('2025-11-20', '-36 months') THEN montant ELSE 0 END) AS m36
    FROM dons WHERE montant > 0 AND date_don < '2025-11-20' GROUP BY id_donateur
),
df AS (
    SELECT id_donateur, SUM(montant) AS montant FROM dons
    WHERE montant > 0 AND type_don = 'ponctuel' AND date_don BETWEEN '2025-11-20' AND '2026-01-31'
    GROUP BY id_donateur
),
cases AS (
    SELECT CASE WHEN h.mois <= 12 THEN 1 WHEN h.mois <= 24 THEN 2 ELSE 3 END       AS recence,
           CASE WHEN h.m36 < 100 THEN 1 WHEN h.m36 < 500 THEN 2 ELSE 3 END         AS niveau,
           g.envoye, COALESCE(df.montant, 0) AS montant, (df.montant IS NOT NULL) AS a_donne
    FROM g JOIN hist h USING (id_donateur) LEFT JOIN df USING (id_donateur)
),
taux AS (
    SELECT recence, niveau,
           AVG(CASE WHEN envoye = 1 THEN montant END)   AS par_envoi,
           AVG(CASE WHEN envoye = 0 THEN montant END)   AS par_temoin,
           AVG(CASE WHEN envoye = 1 THEN a_donne END)   AS taux_don
    FROM cases GROUP BY recence, niveau
),
c AS (
    SELECT segment,
           CASE WHEN mois_sans_don <= 12 THEN 1 WHEN mois_sans_don <= 24 THEN 2 ELSE 3 END AS recence,
           CASE WHEN montant_36m < 100 THEN 1 WHEN montant_36m < 500 THEN 2 ELSE 3 END   AS niveau
    FROM v_ciblage_fa26
    WHERE groupe = 'envoi' AND canal_fa26 LIKE 'courrier%'
)
SELECT
    c.segment,
    COUNT(*)                                                       AS courriers,
    ROUND(SUM(t.taux_don))                                         AS dons_attendus,
    ROUND(SUM(t.par_envoi))                                        AS collecte_attendue,
    ROUND(SUM(MAX(t.par_envoi - COALESCE(t.par_temoin, 0), 0)))    AS dont_effet_du_courrier
FROM c JOIN taux t USING (recence, niveau)
GROUP BY c.segment
ORDER BY collecte_attendue DESC;
