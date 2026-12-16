-- Duas atividades trocam de pavilhão. Ou as duas mudam, ou nenhuma.
BEGIN;
UPDATE atividades SET pavilhao = 'Sul' WHERE titulo = 'Poesia';
UPDATE atividades SET pavilhao = 'Norte' WHERE titulo = 'Troca';
COMMIT;
SELECT titulo, pavilhao FROM atividades WHERE hora = '10h';
