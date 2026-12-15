-- O banco da feira em quatro tabelas, como nas partes IV e V.
DROP TABLE IF EXISTS inscricoes;
DROP TABLE IF EXISTS atividades;
DROP TABLE IF EXISTS pessoas;
DROP TABLE IF EXISTS pavilhoes;

CREATE TABLE pavilhoes (
    id         INTEGER PRIMARY KEY,
    nome       TEXT NOT NULL UNIQUE,
    capacidade INTEGER NOT NULL CHECK (capacidade > 0)
);

CREATE TABLE atividades (
    id          INTEGER PRIMARY KEY,
    hora        TEXT NOT NULL,
    pavilhao_id INTEGER NOT NULL REFERENCES pavilhoes (id),
    titulo      TEXT NOT NULL,
    vagas       INTEGER CHECK (vagas >= 0),
    UNIQUE (hora, pavilhao_id, titulo)
);

CREATE TABLE pessoas (
    id    INTEGER PRIMARY KEY,
    nome  TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);

CREATE TABLE inscricoes (
    pessoa_id    INTEGER NOT NULL REFERENCES pessoas (id),
    atividade_id INTEGER NOT NULL REFERENCES atividades (id),
    PRIMARY KEY (pessoa_id, atividade_id)
);

INSERT INTO pavilhoes (nome, capacidade) VALUES
    ('Norte', 80), ('Sul', 120), ('Leste', 40);

INSERT INTO atividades (hora, pavilhao_id, titulo, vagas) VALUES
    ('10h', 1, 'Poesia', 30),
    ('10h', 2, 'Troca', 50),
    ('14h', 1, 'Autores', 40),
    ('14h', 2, 'Capas', 25),
    ('16h', 2, 'Cordel', 3),
    ('16h', 1, 'Contos', 30),
    ('19h', 2, 'Encerramento', 100),
    ('11h', 1, 'Oficina de zines', NULL);

INSERT INTO pessoas (nome, email) VALUES
    ('Ana Lima', 'ana@exemplo.com'),
    ('Rui Costa', 'rui@exemplo.com'),
    ('Bia Souza', 'bia@exemplo.com'),
    ('Léo Dias', 'leo@exemplo.com'),
    ('Caio Melo', 'caio@exemplo.com');

INSERT INTO inscricoes (pessoa_id, atividade_id) VALUES
    (1, 1), (1, 4), (1, 5),
    (2, 1), (2, 3),
    (3, 5), (3, 7),
    (4, 5), (4, 1);
