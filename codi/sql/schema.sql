PRAGMA foreign_keys = ON;   -- SQLite no ho fa per defecte: s'ha d'activar a cada connexió

CREATE TABLE usuari (
    id_usuari            TEXT PRIMARY KEY,
    nom                  TEXT NOT NULL,
    data_registre        TEXT NOT NULL,           -- ISO 8601
    codi_historia_clinica TEXT NOT NULL UNIQUE
);

CREATE TABLE personal_medic (
    dni            TEXT PRIMARY KEY,
    nom            TEXT NOT NULL,
    num_collegiat  TEXT NOT NULL UNIQUE,
    especialitat   TEXT,                           -- opcional [0..1]
    telefon        TEXT NOT NULL                   -- obligatori per al personal sanitari
);

CREATE TABLE cuidador (
    id_cuidador  INTEGER PRIMARY KEY AUTOINCREMENT,
    nom          TEXT NOT NULL,
    telefon      TEXT NOT NULL,
    id_usuari    TEXT NOT NULL REFERENCES usuari(id_usuari)
);

-- Estat del perfil mèdic (UC-04): només amb perfil ACTIU es monitoritza (precondició d'UC-03)
CREATE TABLE perfil_medic (
    id_usuari    TEXT PRIMARY KEY REFERENCES usuari(id_usuari),
    dni_metge    TEXT NOT NULL REFERENCES personal_medic(dni),
    estat        TEXT NOT NULL DEFAULT 'PENDENT_VALIDACIO'
                 CHECK (estat IN ('PENDENT_VALIDACIO','ACTIU'))
);

CREATE TABLE constant_vital (
    nom      TEXT PRIMARY KEY,
    unitats  TEXT NOT NULL
);

CREATE TABLE dispositiu_iot (
    numero_serie        TEXT PRIMARY KEY,
    nom                 TEXT NOT NULL,
    potencia            REAL NOT NULL CHECK (potencia > 0),
    frequencia_mostreig INTEGER NOT NULL CHECK (frequencia_mostreig > 0),  -- segons
    id_usuari           TEXT NOT NULL REFERENCES usuari(id_usuari)
);

CREATE TABLE dispositiu_constant (
    numero_serie  TEXT REFERENCES dispositiu_iot(numero_serie),
    constant_nom  TEXT REFERENCES constant_vital(nom),
    PRIMARY KEY (numero_serie, constant_nom)
);

CREATE TABLE llindar (
    id_llindar    INTEGER PRIMARY KEY AUTOINCREMENT,
    nom           TEXT NOT NULL,
    constant_nom  TEXT NOT NULL REFERENCES constant_vital(nom),
    id_usuari     TEXT NOT NULL REFERENCES usuari(id_usuari),
    nivell_minim  REAL NOT NULL,
    nivell_maxim  REAL NOT NULL,
    unitats       TEXT NOT NULL,
    nivell_risc   TEXT NOT NULL CHECK (nivell_risc IN ('ALT','MITJA','BAIX')),
    actiu         INTEGER NOT NULL DEFAULT 1,      -- l'usuari pot desactivar-lo (NF003)
    CHECK (nivell_minim <= nivell_maxim),
    UNIQUE (id_usuari, constant_nom, nom)
);

CREATE TABLE mesura (
    numero_serie  TEXT NOT NULL,
    constant_nom  TEXT NOT NULL,
    data_hora     TEXT NOT NULL,
    unitats       TEXT NOT NULL,
    PRIMARY KEY (numero_serie, constant_nom, data_hora),
    FOREIGN KEY (numero_serie, constant_nom)
        REFERENCES dispositiu_constant(numero_serie, constant_nom)
);

CREATE TABLE mesura_valor (
    numero_serie  TEXT NOT NULL,
    constant_nom  TEXT NOT NULL,
    data_hora     TEXT NOT NULL,
    posicio       INTEGER NOT NULL,
    valor         REAL NOT NULL,
    PRIMARY KEY (numero_serie, constant_nom, data_hora, posicio),
    FOREIGN KEY (numero_serie, constant_nom, data_hora)
        REFERENCES mesura(numero_serie, constant_nom, data_hora)
);

CREATE TABLE alerta (
    id_alerta        INTEGER PRIMARY KEY AUTOINCREMENT,
    tipus            TEXT NOT NULL
                     CHECK (tipus IN ('SERVEIS_URGENCIA','PERSONAL_MEDIC','CUIDADOR')),
    nivell_risc      TEXT NOT NULL CHECK (nivell_risc IN ('ALT','MITJA','BAIX')),
    telefon_contacte TEXT NOT NULL,
    data_generacio   TEXT NOT NULL,
    id_usuari        TEXT NOT NULL REFERENCES usuari(id_usuari),
    id_llindar       INTEGER NOT NULL REFERENCES llindar(id_llindar),
    numero_serie     TEXT NOT NULL,
    constant_nom     TEXT NOT NULL,
    data_hora_mesura TEXT NOT NULL,
    estat            TEXT NOT NULL DEFAULT 'PENDENT'
                     CHECK (estat IN ('PENDENT','CONFIRMADA','ESCALADA')),
    data_confirmacio TEXT,
    necessita_ambulancia  INTEGER,
    codi_historia_clinica TEXT,
    clau_acces_temporal   TEXT,
    data_caducitat_clau   TEXT,
    missatge_descriptiu   TEXT,
    id_cuidador           INTEGER REFERENCES cuidador(id_cuidador),
    missatge_instruccions TEXT,
    FOREIGN KEY (numero_serie, constant_nom, data_hora_mesura)
        REFERENCES mesura(numero_serie, constant_nom, data_hora),
    CHECK (tipus <> 'SERVEIS_URGENCIA' OR
           (nivell_risc = 'ALT' AND necessita_ambulancia IS NOT NULL
            AND codi_historia_clinica IS NOT NULL)),
    CHECK (tipus <> 'PERSONAL_MEDIC' OR
           (clau_acces_temporal IS NOT NULL AND data_caducitat_clau IS NOT NULL
            AND missatge_descriptiu IS NOT NULL)),
    CHECK (tipus <> 'CUIDADOR' OR
           (id_cuidador IS NOT NULL AND missatge_instruccions IS NOT NULL
            AND missatge_instruccions <> ''))
);
