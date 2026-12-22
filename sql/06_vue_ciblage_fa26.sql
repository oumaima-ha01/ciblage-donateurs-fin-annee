-- Ciblage de la campagne de fin d'année 2026 : qui reçoit quoi, par quel canal, avec quels montants demandés.
--   * canal choisi selon le segment, l'adresse (NPAI) et le consentement email ;
--   * trois montants proposés, calculés à partir du dernier don ponctuel puis arrondis ;
--   * groupe témoin de 10 % tiré au sort (hachage de l'identifiant, donc reproductible) ;
--   * test A/B sur le premier montant proposé pour les Fidèles et les Occasionnels.
DROP VIEW IF EXISTS v_ciblage_fa26;
CREATE VIEW v_ciblage_fa26 AS
WITH base AS (
    SELECT s.*,
           (CAST(substr(id_donateur, 2) AS INTEGER) * 2654435761) % 100            AS tirage,
           COALESCE(montant_dernier_ponctuel, 30)                                  AS reference,
           (email_valide = 1 AND optin_email = 1)                                  AS joignable_email,
           (npai = 0 AND code_postal IS NOT NULL)                                  AS joignable_courrier
    FROM v_segments s
    WHERE est_doublon = 0 AND segment <> 'Exclus'
),
canal AS (
    SELECT b.*,
        CASE
            WHEN segment = 'Grands donateurs' AND joignable_courrier THEN 'courrier personnalisé + appel'
            WHEN segment = 'Réguliers'        AND joignable_email    THEN 'email de remerciement'
            WHEN segment = 'Réguliers'                               THEN 'aucun'
            WHEN segment IN ('Fidèles', 'Nouveaux', 'Occasionnels', 'À réveiller') AND joignable_courrier
                 THEN CASE WHEN joignable_email THEN 'courrier + email' ELSE 'courrier' END
            WHEN segment = 'Endormis' AND joignable_email            THEN 'email'
            WHEN segment = 'Endormis' AND joignable_courrier AND montant_36m >= 100 THEN 'courrier allégé'
            WHEN segment = 'Perdus'   AND joignable_email            THEN 'email'
            WHEN joignable_email                                     THEN 'email'
            ELSE 'aucun'
        END AS canal_fa26,
        CASE
            WHEN segment IN ('Grands donateurs', 'Réguliers') THEN 'envoi'   -- trop précieux pour un témoin
            WHEN tirage < 10 THEN 'témoin'
            ELSE 'envoi'
        END AS groupe,
        CASE WHEN segment IN ('Fidèles', 'Occasionnels') AND (tirage % 2) = 0 THEN 'B' ELSE 'A' END AS variante
    FROM base b
),
montants AS (
    SELECT c.*,
           reference * CASE variante WHEN 'B' THEN 1.2 ELSE 1.0 END AS m1,
           reference * CASE variante WHEN 'B' THEN 1.8 ELSE 1.5 END AS m2,
           reference * CASE variante WHEN 'B' THEN 2.5 ELSE 2.0 END AS m3
    FROM canal c
)
SELECT
    id_donateur, civilite, prenom, nom, code_postal, email, segment,
    score_r, score_f, score_m, mois_sans_don, montant_36m, montant_dernier_ponctuel,
    canal_fa26, groupe, variante,
    -- arrondi aux montants « ronds » : 5 € sous 50 €, 10 € sous 200 €, 50 € sous 1 000 €, 100 € au-delà
    CAST(CASE WHEN m1 < 50 THEN MAX(10, ROUND(m1 / 5) * 5) WHEN m1 < 200 THEN ROUND(m1 / 10) * 10
         WHEN m1 < 1000 THEN ROUND(m1 / 50) * 50 ELSE ROUND(m1 / 100) * 100 END AS INTEGER) AS demande_1,
    CAST(CASE WHEN m2 < 50 THEN MAX(15, ROUND(m2 / 5) * 5) WHEN m2 < 200 THEN ROUND(m2 / 10) * 10
         WHEN m2 < 1000 THEN ROUND(m2 / 50) * 50 ELSE ROUND(m2 / 100) * 100 END AS INTEGER) AS demande_2,
    CAST(CASE WHEN m3 < 50 THEN MAX(20, ROUND(m3 / 5) * 5) WHEN m3 < 200 THEN ROUND(m3 / 10) * 10
         WHEN m3 < 1000 THEN ROUND(m3 / 50) * 50 ELSE ROUND(m3 / 100) * 100 END AS INTEGER) AS demande_3,
    'FA26-' || CASE segment
        WHEN 'Grands donateurs' THEN 'GD' WHEN 'Réguliers' THEN 'RG' WHEN 'Fidèles' THEN 'FI'
        WHEN 'Nouveaux' THEN 'NV' WHEN 'Occasionnels' THEN 'OC' WHEN 'À réveiller' THEN 'AR'
        WHEN 'Endormis' THEN 'EN' ELSE 'PE' END || '-' || variante                AS code_offre
FROM montants;
