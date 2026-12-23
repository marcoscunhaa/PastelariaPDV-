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

## Dados
O banco é criado automaticamente em `data/pastelaria.db`. O diretório `data/backups` recebe exportações SQL manuais/automáticas conforme a evolução do projeto.

## Estado desta entrega
Esta é a base executável inicial: infraestrutura, autenticação com Argon2id, perfis, cadastros de produtos/usuários e fluxo inicial de venda com persistência transacional. Recursos financeiros avançados, relatórios, auditoria detalhada, migrações versionadas, estornos e empacotamento ainda precisam ser concluídos e testados antes de operação comercial.
