-- Grille récence × fréquence : combien de donateurs dans chaque case (base de la carte de chaleur).
SELECT score_r, score_f, COUNT(*) AS donateurs, ROUND(SUM(montant_12m)) AS collecte_12m
FROM v_segments
WHERE est_doublon = 0 AND segment <> 'Exclus'
GROUP BY score_r, score_f
ORDER BY score_r DESC, score_f;
