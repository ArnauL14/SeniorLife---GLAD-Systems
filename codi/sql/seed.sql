-- =====================================================================
-- SeniorLife · GLAD Systems · seed.sql
-- Dades INVENTADES per a la demo i els tests (P11).
-- Coherents amb els wireframes: la Maria Soler, el Dr. Peña, l'Antonio...
-- Cal executar-lo sobre una BD buida creada amb schema.sql.
-- =====================================================================
PRAGMA foreign_keys = ON;

-- ---------------------------------------------------------------------
-- Usuaris
-- ---------------------------------------------------------------------
INSERT INTO usuari (id_usuari, nom, data_registre, codi_historia_clinica) VALUES
    ('MSOLER01', 'Maria Soler',  '2026-12-01T10:00:00+01:00', 'HC-20931'),
    -- Usuari amb el perfil mèdic encara sense validar (per testejar la precondició d'UC-03)
    ('JPUIG02',  'Josep Puig',   '2026-12-05T17:30:00+01:00', 'HC-31407');

-- ---------------------------------------------------------------------
-- Personal mèdic (DNI i telèfons fictiços)
-- ---------------------------------------------------------------------
INSERT INTO personal_medic (dni, nom, num_collegiat, especialitat, telefon) VALUES
    ('00000001A', 'Pascual Peña', '08/12345', 'Medicina de família', '+34600000001');

-- ---------------------------------------------------------------------
-- Cuidadors (el contacte designat per rebre alertes amb instruccions)
-- ---------------------------------------------------------------------
INSERT INTO cuidador (nom, telefon, id_usuari) VALUES
    ('Antonio Garcia', '+34600000002', 'MSOLER01');

-- ---------------------------------------------------------------------
-- Perfils mèdics
--   Maria: validat pel Dr. Peña -> es monitoritza
--   Josep: pendent de validació -> NO s'ha de monitoritzar
-- ---------------------------------------------------------------------
INSERT INTO perfil_medic (id_usuari, dni_metge, estat) VALUES
    ('MSOLER01', '00000001A', 'ACTIU'),
    ('JPUIG02',  '00000001A', 'PENDENT_VALIDACIO');

-- ---------------------------------------------------------------------
-- Constants vitals (les de l'enunciat)
-- ---------------------------------------------------------------------
INSERT INTO constant_vital (nom, unitats) VALUES
    ('freq_cardiaca',   'bpm'),
    ('electrocardiograma', 'mV'),
    ('temperatura',     '°C'),
    ('son',             'hores'),
    ('oxigen',          '% SpO2'),
    ('passos',          'passos/dia');

-- ---------------------------------------------------------------------
-- Dispositiu IoT de la Maria (mateix número de sèrie que al wireframe G)
-- frequencia_mostreig en segons (5 min = 300 s)
-- ---------------------------------------------------------------------
INSERT INTO dispositiu_iot (numero_serie, nom, potencia, frequencia_mostreig, id_usuari) VALUES
    ('SLW-20931', 'SL-Watch 2', 0.5, 300, 'MSOLER01');

INSERT INTO dispositiu_constant (numero_serie, constant_nom) VALUES
    ('SLW-20931', 'freq_cardiaca'),
    ('SLW-20931', 'electrocardiograma'),
    ('SLW-20931', 'temperatura'),
    ('SLW-20931', 'son'),
    ('SLW-20931', 'oxigen'),
    ('SLW-20931', 'passos');

-- ---------------------------------------------------------------------
-- Llindars de la Maria (configurats pel Dr. Peña, pantalla G)
--
-- Un llindar té UN sol nivell de risc. Per modelar "mitjà si surt de
-- 50-110, alt si surt de 40-140" es defineixen DOS llindars sobre la
-- mateixa constant: el servei ha d'aplicar el de risc més alt entre
-- tots els que se superin.
-- ---------------------------------------------------------------------
INSERT INTO llindar (nom, constant_nom, id_usuari, nivell_minim, nivell_maxim, unitats, nivell_risc, actiu) VALUES
    ('FC alerta',      'freq_cardiaca', 'MSOLER01',  50,    110,   'bpm',    'MITJA', 1),
    ('FC crítica',     'freq_cardiaca', 'MSOLER01',  40,    140,   'bpm',    'ALT',   1),
    ('SpO2 alerta',    'oxigen',        'MSOLER01',  92,    100,   '% SpO2', 'MITJA', 1),
    ('SpO2 crítica',   'oxigen',        'MSOLER01',  88,    100,   '% SpO2', 'ALT',   1),
    ('Temperatura',    'temperatura',   'MSOLER01',  35.5,  37.8,  '°C',     'BAIX',  1),
    ('Activitat',      'passos',        'MSOLER01',  1500,  50000, 'passos/dia', 'BAIX', 1),
    -- La Maria ha desactivat el son (pantalla E): el llindar existeix però no s'avalua
    ('Son',            'son',           'MSOLER01',  5,     10,    'hores', 'BAIX',  0);

-- ---------------------------------------------------------------------
-- Mesures NORMALS d'exemple (dins de llindar -> no han de generar alerta).
-- Les mesures fora de llindar (p. ex. 128 bpm) les envia el simulador
-- del wearable durant la demo, perquè l'alerta es generi pel codi i no
-- vingui ja feta del seed.
-- ---------------------------------------------------------------------
INSERT INTO mesura (numero_serie, constant_nom, data_hora, unitats) VALUES
    ('SLW-20931', 'freq_cardiaca',      '2026-12-15T14:00:00+01:00', 'bpm'),
    ('SLW-20931', 'freq_cardiaca',      '2026-12-15T14:05:00+01:00', 'bpm'),
    ('SLW-20931', 'freq_cardiaca',      '2026-12-15T14:10:00+01:00', 'bpm'),
    ('SLW-20931', 'oxigen',             '2026-12-15T14:00:00+01:00', '% SpO2'),
    ('SLW-20931', 'oxigen',             '2026-12-15T14:15:00+01:00', '% SpO2'),
    ('SLW-20931', 'temperatura',        '2026-12-15T14:00:00+01:00', '°C'),
    ('SLW-20931', 'electrocardiograma', '2026-12-15T14:00:00+01:00', 'mV');

INSERT INTO mesura_valor (numero_serie, constant_nom, data_hora, posicio, valor) VALUES
    ('SLW-20931', 'freq_cardiaca',      '2026-12-15T14:00:00+01:00', 0, 72),
    ('SLW-20931', 'freq_cardiaca',      '2026-12-15T14:05:00+01:00', 0, 75),
    ('SLW-20931', 'freq_cardiaca',      '2026-12-15T14:10:00+01:00', 0, 78),
    ('SLW-20931', 'oxigen',             '2026-12-15T14:00:00+01:00', 0, 96),
    ('SLW-20931', 'oxigen',             '2026-12-15T14:15:00+01:00', 0, 97),
    ('SLW-20931', 'temperatura',        '2026-12-15T14:00:00+01:00', 0, 36.4),
    -- Un ECG és una mesura amb diversos valors (1..*)
    ('SLW-20931', 'electrocardiograma', '2026-12-15T14:00:00+01:00', 0, 0.10),
    ('SLW-20931', 'electrocardiograma', '2026-12-15T14:00:00+01:00', 1, 0.85),
    ('SLW-20931', 'electrocardiograma', '2026-12-15T14:00:00+01:00', 2, -0.15),
    ('SLW-20931', 'electrocardiograma', '2026-12-15T14:00:00+01:00', 3, 0.30),
    ('SLW-20931', 'electrocardiograma', '2026-12-15T14:00:00+01:00', 4, 0.12);

-- No s'insereix cap alerta: les genera el sistema.
