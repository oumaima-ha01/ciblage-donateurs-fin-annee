-- Performance de chaque campagne : envois, dons rattachés, taux de réponse, coût et rendement.
WITH envois AS (
    SELECT id_campagne, COUNT(*) AS envois FROM sollicitations GROUP BY id_campagne
),
retours AS (
    SELECT id_campagne, COUNT(*) AS dons, SUM(montant) AS collecte
    FROM dons WHERE montant > 0 AND id_campagne IS NOT NULL
    GROUP BY id_campagne
)
SELECT
    c.id_campagne, c.libelle, c.date_envoi, c.canal,
    e.envois,
    COALESCE(r.dons, 0)                                         AS dons,
    ROUND(COALESCE(r.dons, 0) * 100.0 / e.envois, 2)            AS taux_reponse_pct,
    ROUND(COALESCE(r.collecte, 0))                              AS collecte,
    ROUND(r.collecte / r.dons, 1)                               AS don_moyen,
    ROUND(e.envois * c.cout_unitaire)                           AS cout,
    ROUND(COALESCE(r.collecte, 0) / (e.envois * c.cout_unitaire), 1) AS euros_collectes_par_euro_depense
FROM campagnes c
JOIN envois e USING (id_campagne)
LEFT JOIN retours r USING (id_campagne)
ORDER BY c.date_envoi;
