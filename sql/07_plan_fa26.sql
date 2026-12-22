-- Plan de la campagne : volumes par segment et par canal, et coût d'envoi.
-- Coûts unitaires (hypothèses) : courrier 0,95 €, courrier allégé 0,60 €, email 0,01 €, appel 4,00 €.
SELECT
    segment,
    canal_fa26,
    SUM(groupe = 'envoi')                                                    AS envois,
    SUM(groupe = 'témoin')                                                   AS temoins,
    ROUND(SUM(CASE WHEN groupe = 'envoi' THEN
        CASE canal_fa26
            WHEN 'courrier personnalisé + appel' THEN 0.95 + 4.00
            WHEN 'courrier + email'              THEN 0.95 + 0.01
            WHEN 'courrier'                      THEN 0.95
            WHEN 'courrier allégé'               THEN 0.60
            WHEN 'email'                         THEN 0.01
            WHEN 'email de remerciement'         THEN 0.01
            ELSE 0 END END), 2)                                              AS cout_envoi,
    ROUND(AVG(demande_1))                                                    AS demande_1_moyenne
FROM v_ciblage_fa26
GROUP BY segment, canal_fa26
ORDER BY CASE segment
    WHEN 'Grands donateurs' THEN 1 WHEN 'Réguliers' THEN 2 WHEN 'Fidèles' THEN 3 WHEN 'Nouveaux' THEN 4
    WHEN 'Occasionnels' THEN 5 WHEN 'À réveiller' THEN 6 WHEN 'Endormis' THEN 7 ELSE 8 END, envois DESC;
