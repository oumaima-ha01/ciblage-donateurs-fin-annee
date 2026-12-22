-- Vue segments : chaque donateur reçoit un seul segment, dans l'ordre de priorité ci-dessous.
-- Les doublons (même prénom, nom et code postal) sont repérés : seule la fiche la plus ancienne est gardée.
DROP VIEW IF EXISTS v_segments;
CREATE VIEW v_segments AS
WITH p AS (SELECT date('2026-11-30') AS arrete),
fiche AS (
    SELECT dn.*,
           CASE WHEN email LIKE '%_@_%._%' AND email NOT LIKE '%@%@%' AND email NOT LIKE '%.'
                     AND lower(email) NOT LIKE '%gmial%' THEN 1 ELSE 0 END             AS email_valide,
           ROW_NUMBER() OVER (PARTITION BY lower(prenom), lower(nom), code_postal
                              ORDER BY date_creation, id_donateur) - 1                  AS rang_doublon
    FROM donateurs dn
)
SELECT
    r.*,
    f.civilite, f.prenom, f.nom, f.code_postal, f.email, f.email_valide, f.optin_email,
    f.npai, f.decede, f.stop_sollicitation,
    CASE WHEN f.rang_doublon > 0 AND f.code_postal IS NOT NULL THEN 1 ELSE 0 END        AS est_doublon,
    CASE
        WHEN f.decede = 1 OR f.stop_sollicitation = 1                         THEN 'Exclus'
        WHEN r.dernier_prelevement > date(p.arrete, '-2 months')              THEN 'Réguliers'
        WHEN r.montant_24m >= 1000 OR r.don_max_24m >= 500                    THEN 'Grands donateurs'
        WHEN r.premier_don > date(p.arrete, '-12 months')                     THEN 'Nouveaux'
        WHEN r.mois_sans_don <= 12 AND r.nb_dons_36m >= 3                     THEN 'Fidèles'
        WHEN r.mois_sans_don <= 12                                            THEN 'Occasionnels'
        WHEN r.mois_sans_don <= 24                                            THEN 'À réveiller'
        WHEN r.mois_sans_don <= 36                                            THEN 'Endormis'
        ELSE 'Perdus'
    END AS segment
FROM v_rfm r
JOIN fiche f USING (id_donateur)
CROSS JOIN p;
