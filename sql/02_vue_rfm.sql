-- Vue RFM : une ligne par donateur, calculée à la date d'arrêté (30/11/2026).
--   R (récence)   : mois depuis le dernier don, en seuils lisibles ;
--   F (fréquence) : nombre de dons sur 36 mois ;
--   M (montant)   : cumul sur 36 mois, en quintiles (NTILE).
DROP VIEW IF EXISTS v_rfm;
CREATE VIEW v_rfm AS
WITH p AS (SELECT date('2026-11-30') AS arrete),
d AS (
    SELECT dons.* FROM dons, p
    WHERE montant > 0 AND date_don <= p.arrete
),
agg AS (
    SELECT
        d.id_donateur,
        MIN(date_don)                                                               AS premier_don,
        MAX(date_don)                                                               AS dernier_don,
        MAX(CASE WHEN type_don = 'régulier' THEN date_don END)                      AS dernier_prelevement,
        SUM(CASE WHEN date_don > date(p.arrete, '-36 months') THEN 1 ELSE 0 END)    AS nb_dons_36m,
        SUM(CASE WHEN date_don > date(p.arrete, '-12 months') THEN montant ELSE 0 END) AS montant_12m,
        SUM(CASE WHEN date_don > date(p.arrete, '-24 months') THEN montant ELSE 0 END) AS montant_24m,
        SUM(CASE WHEN date_don > date(p.arrete, '-36 months') THEN montant ELSE 0 END) AS montant_36m,
        MAX(CASE WHEN date_don > date(p.arrete, '-24 months') THEN montant END)     AS don_max_24m,
        SUM(CASE WHEN type_don = 'IFI' THEN 1 ELSE 0 END)                           AS nb_dons_ifi,
        SUM(montant)                                                                AS montant_total
    FROM d, p
    GROUP BY d.id_donateur
),
dernier_ponctuel AS (                      -- base des montants demandés
    SELECT id_donateur, montant AS montant_dernier_ponctuel
    FROM (
        SELECT id_donateur, montant,
               ROW_NUMBER() OVER (PARTITION BY id_donateur ORDER BY date_don DESC, id_don DESC) AS rn
        FROM d WHERE type_don = 'ponctuel'
    ) WHERE rn = 1
),
r AS (
    SELECT a.*, dp.montant_dernier_ponctuel,
           CAST((julianday(p.arrete) - julianday(a.dernier_don)) / 30.44 AS INTEGER) AS mois_sans_don
    FROM agg a CROSS JOIN p
    LEFT JOIN dernier_ponctuel dp USING (id_donateur)
)
SELECT
    r.*,
    CASE WHEN mois_sans_don <= 3 THEN 5 WHEN mois_sans_don <= 6 THEN 4
         WHEN mois_sans_don <= 12 THEN 3 WHEN mois_sans_don <= 24 THEN 2 ELSE 1 END   AS score_r,
    CASE WHEN nb_dons_36m >= 9 THEN 5 WHEN nb_dons_36m >= 5 THEN 4
         WHEN nb_dons_36m >= 3 THEN 3 WHEN nb_dons_36m = 2 THEN 2 ELSE 1 END          AS score_f,
    NTILE(5) OVER (ORDER BY montant_36m)                                              AS score_m
FROM r;
