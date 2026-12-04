# Oficina Horizonte | Site de agendamento

Site responsivo de uma oficina fictícia, com apresentação de serviços e formulário de solicitação de horário.

## Funcionalidades

- Layout adaptado para celular e desktop.
- Navegação por seções, contato telefônico e informações de atendimento.
- Formulário com validação nativa, limite de data passada e confirmação acessível.
- A solicitação fica no `localStorage` do navegador. Nenhum dado é enviado a um servidor.

## Como abrir

Abra `index.html` no navegador. Não é necessário instalar dependências nem iniciar servidor. A foto de capa e as fontes vêm de serviços externos e precisam de internet.

## Estrutura

- `index.html`: conteúdo e formulário.
- `estilos.css`: identidade visual e regras responsivas.
- `agendamento.js`: validação e armazenamento local da demonstração.

## Próximos passos

Conectar a um backend com envio real, persistir horários disponíveis, proteger dados pessoais e adicionar confirmação por e-mail ou WhatsApp. Antes de usar comercialmente, trocar o nome, endereço, telefone, imagem e horários fictícios.
