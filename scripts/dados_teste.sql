-- DADOS DE TESTE. Não use estas contas em produção.
-- Carregue com: python scripts/carregar_dados_teste.py
BEGIN;

-- Usuários
INSERT OR IGNORE INTO users (full_name, username, password_hash, role, active, created_by, created_at)
VALUES ('Carlos Supervisor', 'supervisor', '$argon2id$v=19$m=65536,t=3,p=4$LfMSOpeW0JoguaUHS0z/3A$fWyFdXX8P1c+WCeqsQVAcPlKy9+UNlDkHkVAyvPu2JA', 'SUPERVISOR', 1, (SELECT id FROM users WHERE username='admin'), strftime('%Y-%m-%d %H:%M:%f','now','localtime'));
INSERT OR IGNORE INTO users (full_name, username, password_hash, role, active, created_by, created_at)
VALUES ('Maria Vendedora', 'maria', '$argon2id$v=19$m=65536,t=3,p=4$jeKxxqGGMKT0G/yg762bcg$cT95xcoopHDbxwhBmRbb9msYA6CZcIT4EF+aMKyUSUM', 'VENDEDOR', 1, (SELECT id FROM users WHERE username='admin'), strftime('%Y-%m-%d %H:%M:%f','now','localtime'));
INSERT OR IGNORE INTO users (full_name, username, password_hash, role, active, created_by, created_at)
VALUES ('João Vendedor', 'joao', '$argon2id$v=19$m=65536,t=3,p=4$JH8rfPubNgSnEkBLGBdCRw$RCK8mKwd7PZqslELMBqMWM7W8B6vBOjOowETFuabDU0', 'VENDEDOR', 1, (SELECT id FROM users WHERE username='admin'), strftime('%Y-%m-%d %H:%M:%f','now','localtime'));
INSERT OR IGNORE INTO users (full_name, username, password_hash, role, active, created_by, created_at)
VALUES ('Vendedor Inativo', 'inativo', '$argon2id$v=19$m=65536,t=3,p=4$zSnSUe+Fa8JN8Ubgtkfhzg$g5GgpQCJTxQInzVpc3sXpgTuujr7jaVWIlpGIEF/s5U', 'VENDEDOR', 0, (SELECT id FROM users WHERE username='admin'), strftime('%Y-%m-%d %H:%M:%f','now','localtime'));

-- Pastéis Salgados
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Pastel de carne', 'Pastéis Salgados', 900, 'T001', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Pastel de carne');
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Pastel de queijo', 'Pastéis Salgados', 800, 'T002', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Pastel de queijo');
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Pastel de frango com catupiry', 'Pastéis Salgados', 1000, 'T003', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Pastel de frango com catupiry');
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Pastel de pizza', 'Pastéis Salgados', 950, 'T004', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Pastel de pizza');
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Pastel misto', 'Pastéis Salgados', 950, 'T005', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Pastel misto');
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Pastel de calabresa', 'Pastéis Salgados', 950, 'T006', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Pastel de calabresa');

-- Pastéis Doces
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Pastel de chocolate', 'Pastéis Doces', 900, 'T007', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Pastel de chocolate');
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Pastel de banana com canela', 'Pastéis Doces', 850, 'T008', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Pastel de banana com canela');
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Pastel de Romeu e Julieta', 'Pastéis Doces', 950, 'T009', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Pastel de Romeu e Julieta');
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Pastel de doce de leite', 'Pastéis Doces', 900, 'T010', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Pastel de doce de leite');

-- Bebidas
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Refrigerante lata', 'Bebidas', 600, 'T011', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Refrigerante lata');
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Suco de laranja', 'Bebidas', 800, 'T012', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Suco de laranja');
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Caldo de cana', 'Bebidas', 700, 'T013', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Caldo de cana');
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Água mineral', 'Bebidas', 300, 'T014', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Água mineral');
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Água com gás', 'Bebidas', 400, 'T015', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Água com gás');

-- Doces
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Brigadeiro', 'Doces', 350, 'T016', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Brigadeiro');
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Pudim', 'Doces', 700, 'T017', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Pudim');

-- Combos
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Combo individual: pastel e refrigerante', 'Combos', 1400, 'T018', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Combo individual: pastel e refrigerante');
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Combo casal: 2 pastéis e 2 sucos', 'Combos', 3200, 'T019', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Combo casal: 2 pastéis e 2 sucos');
INSERT INTO products (name, category, price_cents, code, active, created_at)
SELECT 'Combo família: 4 pastéis e 4 refrigerantes', 'Combos', 5500, 'T020', 1, strftime('%Y-%m-%d %H:%M:%f','now','localtime')
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name='Combo família: 4 pastéis e 4 refrigerantes');

COMMIT;
