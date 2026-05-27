-- Sample data for ControlFinc MySQL backend
-- Execute this script no MySQL Workbench ou com mysql CLI.

USE controlfinc;

-- Inserir um usuário de teste (senhas no app são armazenadas em Base64).
INSERT INTO usuarios (nome, email, senha, orcamento, data_cadastro, ativo)
VALUES
  ('Maria Silva', 'maria.silva@example.com', 'c2VuaGEyMzQ=', 2500, NOW(), 1),
  ('João Pereira', 'joao.pereira@example.com', 'c2VuaGExMjM=', 1800, NOW(), 1);

-- Inserir gastos para os usuários criados.
INSERT INTO gastos (usuario_id, descricao, valor, categoria, data, data_criacao)
VALUES
  (LAST_INSERT_ID() - 1, 'Mercado semanal', 120.50, 'Alimentação', '2026-05-15', NOW()),
  (LAST_INSERT_ID() - 1, 'Conta de luz', 95.20, 'Utilidades', '2026-05-20', NOW()),
  (LAST_INSERT_ID() - 1, 'Academia', 70.00, 'Saúde', '2026-05-18', NOW()),
  (LAST_INSERT_ID(), 'Gasolina', 180.00, 'Transporte', '2026-05-16', NOW()),
  (LAST_INSERT_ID(), 'Cinema com amigos', 45.00, 'Lazer', '2026-05-22', NOW()),
  (LAST_INSERT_ID(), 'Curso online', 120.00, 'Educação', '2026-05-23', NOW());

-- Consultas para validar os dados
SELECT * FROM usuarios ORDER BY id;
SELECT * FROM gastos ORDER BY id;
SELECT g.*, u.nome, u.email
FROM gastos g
JOIN usuarios u ON g.usuario_id = u.id
ORDER BY g.data_criacao DESC;
