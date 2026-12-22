-- Les quatre chiffres du haut du tableau de bord, sur les 12 mois glissants (01/12/2025 au 30/11/2026).
WITH s AS (SELECT * FROM v_segments WHERE est_doublon = 0),
d AS (SELECT * FROM dons WHERE montant > 0 AND date_don <= '2026-11-30'),
avant AS (SELECT DISTINCT id_donateur FROM d WHERE date_don > '2024-11-30' AND date_don <= '2025-11-30'),
apres AS (SELECT DISTINCT id_donateur FROM d WHERE date_don > '2025-11-30')
SELECT
    (SELECT ROUND(SUM(montant_12m)) FROM s)                                   AS collecte_12m,
    (SELECT COUNT(*) FROM s WHERE montant_12m > 0)                            AS donateurs_actifs_12m,
    (SELECT ROUND(AVG(montant), 1) FROM d
      WHERE type_don = 'ponctuel' AND date_don > '2025-11-30')                AS don_ponctuel_moyen,
    (SELECT ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM avant), 1)
       FROM avant WHERE id_donateur IN (SELECT id_donateur FROM apres))        AS taux_fidelisation_pct;
