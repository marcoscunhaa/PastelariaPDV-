# Pastelaria PDV

Aplicação desktop local em Python, PySide6, SQLAlchemy e SQLite.

## Requisitos
- Python 3.10+
- Windows ou Linux

## Instalação
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux: source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Primeiro acesso
Na primeira execução é criado um administrador inicial:
- Usuário: `admin`
- Senha: `admin123`

**Altere essa senha imediatamente após entrar.** Esta credencial inicial existe apenas para bootstrap local e deve ser substituída antes do uso comercial.

## Executável para Windows
Baixe `PastelariaPDV.exe` na página de Releases e execute (Windows 10 ou 11, 64 bits).
A pasta `data/` é criada ao lado do executável na primeira abertura.

## Dados e backup
- `data/pastelaria.db`: banco usado durante o funcionamento.
- `data/pastelaria.sql`: cópia completa, regravada a cada alteração e lida ao abrir.

Para fazer backup, copie o `pastelaria.sql`. Para restaurar, feche o sistema, coloque o
arquivo em `data/` e abra de novo. O arquivo contém os hashes das senhas: guarde-o em local seguro.

## Estado desta entrega
Esta é a base executável inicial: infraestrutura, autenticação com Argon2id, perfis, cadastros de produtos/usuários e fluxo inicial de venda com persistência transacional. Recursos financeiros avançados, relatórios, auditoria detalhada, migrações versionadas, estornos e empacotamento ainda precisam ser concluídos e testados antes de operação comercial.
