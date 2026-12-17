-- Desafio 1: inscritos, vagas e vagas livres de cada atividade com limite.
SELECT a.titulo,
       count(i.pessoa_id) AS inscritos,
       a.vagas,
       a.vagas - count(i.pessoa_id) AS livres
FROM atividades AS a
LEFT JOIN inscricoes AS i ON i.atividade_id = a.id
WHERE a.vagas IS NOT NULL
GROUP BY a.id
ORDER BY livres, a.titulo;
