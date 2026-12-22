-- Contrôles de qualité à lancer avant chaque extraction.
SELECT 'Fiches en double (même prénom, nom, code postal)' AS controle,
       (SELECT COUNT(*) FROM v_segments WHERE est_doublon = 1) AS nombre
UNION ALL
SELECT 'Emails mal formés',
       (SELECT COUNT(*) FROM v_segments WHERE email IS NOT NULL AND email_valide = 0)
UNION ALL
SELECT 'Code postal manquant', (SELECT COUNT(*) FROM donateurs WHERE code_postal IS NULL)
UNION ALL
SELECT 'Adresses NPAI (courrier revenu)', (SELECT COUNT(*) FROM donateurs WHERE npai = 1)
UNION ALL
SELECT 'Décédés ou opposés ayant reçu le dernier courrier',
       (SELECT COUNT(DISTINCT s.id_donateur) FROM sollicitations s JOIN donateurs d USING (id_donateur)
        WHERE s.id_campagne = 'RE26' AND (d.decede = 1 OR d.stop_sollicitation = 1))
UNION ALL
SELECT 'Dons à 0 € ou négatifs', (SELECT COUNT(*) FROM dons WHERE montant <= 0)
UNION ALL
SELECT 'Dons datés dans le futur', (SELECT COUNT(*) FROM dons WHERE date_don > '2026-11-30')
UNION ALL
SELECT 'Dons sans donateur connu',
       (SELECT COUNT(*) FROM dons g LEFT JOIN donateurs d USING (id_donateur) WHERE d.id_donateur IS NULL);
