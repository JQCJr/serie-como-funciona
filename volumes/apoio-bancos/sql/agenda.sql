-- A agenda em uma tabela só, como nas partes I a III.
DROP TABLE IF EXISTS inscricoes;
DROP TABLE IF EXISTS atividades;
DROP TABLE IF EXISTS pessoas;
DROP TABLE IF EXISTS pavilhoes;
CREATE TABLE atividades (
    id       INTEGER PRIMARY KEY,
    hora     TEXT NOT NULL,
    pavilhao TEXT NOT NULL,
    titulo   TEXT NOT NULL,
    vagas    INTEGER
);
INSERT INTO atividades (hora, pavilhao, titulo, vagas) VALUES
    ('10h', 'Norte', 'Poesia', 30),
    ('10h', 'Sul', 'Troca', 50),
    ('14h', 'Norte', 'Autores', 40),
    ('14h', 'Sul', 'Capas', 25),
    ('16h', 'Sul', 'Cordel', 20),
    ('16h', 'Norte', 'Contos', 30),
    ('19h', 'Sul', 'Encerramento', 100),
    ('11h', 'Norte', 'Oficina de zines', NULL);
