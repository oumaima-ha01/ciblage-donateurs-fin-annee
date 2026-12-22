-- Schéma de la base donateurs fictive (SQLite).
-- Une ligne par donateur, une ligne par don, une ligne par envoi.

CREATE TABLE donateurs (
    id_donateur         TEXT PRIMARY KEY,
    civilite            TEXT,
    prenom              TEXT,
    nom                 TEXT,
    annee_naissance     INTEGER,
    code_postal         TEXT,
    email               TEXT,
    optin_email         INTEGER NOT NULL DEFAULT 0,   -- 1 = accepte les emails
    optin_sms           INTEGER NOT NULL DEFAULT 0,
    npai                INTEGER NOT NULL DEFAULT 0,   -- 1 = courrier revenu « n'habite pas à l'adresse indiquée »
    decede              INTEGER NOT NULL DEFAULT 0,
    stop_sollicitation  INTEGER NOT NULL DEFAULT 0,   -- 1 = ne souhaite plus être sollicité
    canal_recrutement   TEXT,
    date_creation       TEXT
);

CREATE TABLE campagnes (
    id_campagne    TEXT PRIMARY KEY,
    libelle        TEXT,
    date_envoi     TEXT,
    canal          TEXT,            -- courrier, email
    cout_unitaire  REAL             -- euros par envoi (hypothèse)
);

CREATE TABLE dons (
    id_don        TEXT PRIMARY KEY,
    id_donateur   TEXT NOT NULL REFERENCES donateurs(id_donateur),
    date_don      TEXT NOT NULL,
    montant       REAL NOT NULL,
    canal         TEXT,             -- courrier, web, prélèvement, téléphone
    type_don      TEXT,             -- ponctuel, régulier, IFI
    id_campagne   TEXT REFERENCES campagnes(id_campagne)
);

CREATE TABLE sollicitations (       -- qui a reçu quoi
    id_campagne   TEXT NOT NULL REFERENCES campagnes(id_campagne),
    id_donateur   TEXT NOT NULL REFERENCES donateurs(id_donateur)
);

CREATE TABLE temoins (              -- groupe témoin : tiré au sort, volontairement non sollicité
    id_campagne   TEXT NOT NULL REFERENCES campagnes(id_campagne),
    id_donateur   TEXT NOT NULL REFERENCES donateurs(id_donateur)
);

CREATE INDEX idx_dons_donateur ON dons(id_donateur, date_don);
CREATE INDEX idx_dons_campagne ON dons(id_campagne);
CREATE INDEX idx_solli ON sollicitations(id_campagne, id_donateur);
CREATE INDEX idx_temoins ON temoins(id_campagne, id_donateur);
