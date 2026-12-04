# Estoque em Dia

Sistema simples de cadastro e controle de estoque feito em PHP 8 e MySQL.

## O que faz

- Cadastra produto, código, categoria, saldo inicial e estoque mínimo.
- Registra entrada e saída sem permitir saldo negativo.
- Mantém histórico das movimentações.
- Mostra quantidade de produtos e itens no nível mínimo.
- Usa consultas preparadas, token CSRF, validação e transação no banco.

## Requisitos

PHP 8.1+ com `pdo_mysql` e MySQL 8+. O arquivo `estrutura.sql` cria o banco e as tabelas.

## Configuração e execução

1. Importe `estrutura.sql` no MySQL.
2. Configure as variáveis `ESTOQUE_DB_HOST`, `ESTOQUE_DB_NOME`, `ESTOQUE_DB_USUARIO` e `ESTOQUE_DB_SENHA` no ambiente. Os valores padrão são para instalação local.
3. Na pasta do projeto, execute `php -S 127.0.0.1:8000` e abra `http://127.0.0.1:8000`.

Não coloque senhas reais no Git. Em ambientes compartilhados, crie um usuário MySQL dedicado com permissões mínimas.

## Estrutura

- `index.php`: painel, formulários e regras de movimentação.
- `config.php`: conexão PDO via variáveis de ambiente.
- `estrutura.sql`: banco e tabelas.
- `estilos.css`: interface responsiva em português.

## Próximos passos

Adicionar autenticação, busca e paginação, edição de produtos, exportação CSV e testes automatizados de integração com banco. O MVP é demonstrativo e não inclui usuários nem controle de acesso por perfil.
