-- Fichier pour l'imprimeur-routeur : uniquement les courriers à envoyer, avec le code offre
-- imprimé sur le bulletin (il permet de rattacher chaque don au segment et à la variante).
SELECT
    id_donateur, civilite, prenom, nom, code_postal,
    code_offre, demande_1, demande_2, demande_3
FROM v_ciblage_fa26
WHERE groupe = 'envoi'
  AND canal_fa26 LIKE 'courrier%'
ORDER BY code_postal, nom;
