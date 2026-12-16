-- Uma alteração grande, vista por dentro e depois desfeita.
BEGIN;
DELETE FROM atividades WHERE pavilhao = 'Sul';
SELECT count(*) AS restam FROM atividades;
ROLLBACK;
SELECT count(*) AS restam FROM atividades;
