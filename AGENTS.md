# Especificação para implementação da API

## Objetivo

Considerando as especificações técnicas e o cenário descritos no `README.md`, implementar uma API com FastAPI que atenda integralmente aos requisitos funcionais e não funcionais do projeto.

Antes de iniciar a implementação, o agente deve analisar o `README.md` e os demais arquivos existentes no repositório para identificar a arquitetura atual, os endpoints esperados, o modelo de dados, as regras de negócio e as tecnologias já adotadas.

## Requisitos gerais

- Desenvolver uma API REST em FastAPI, com respostas em JSON.
- Manter compatibilidade com a estrutura e as convenções já presentes no projeto.
- Registrar as versões das dependências e evitar bibliotecas desnecessárias.
- Implementar validações adequadas para dados de entrada e mensagens claras de erro.
- Usar respostas HTTP consistentes, incluindo os códigos de status apropriados.
- Preparar a API para execução em ambiente local e em ambiente de produção.
- Não alterar contratos ou regras já definidos no `README.md` sem justificativa explícita na documentação.

## Documentação

O `README.md` atualizado deve conter, no mínimo:

- descrição da finalidade da API;
- tecnologias e versões utilizadas;
- estrutura principal do projeto;
- requisitos e variáveis de ambiente necessárias;
- comandos para instalar dependências e iniciar a aplicação;
- instruções para executar testes;
- exemplos dos principais endpoints;
- instruções para executar RabbitMQ e demais serviços auxiliares;
- descrição do processo de autenticação JWT;
- observações sobre segurança, escalabilidade e implantação.

## Assincronia e alta disponibilidade

- Implementar operações assíncronas sempre que houver espera por banco de dados, serviços HTTP ou mensageria.
- Utilizar RabbitMQ para desacoplar tarefas que não precisam ser executadas de forma síncrona.
- Registrar e publicar mensagens de forma segura, com tratamento de falhas e possibilidade de reprocessamento.
- Garantir que erros na mensageria não corrompam o fluxo principal da API e sejam registrados nos logs.
- Projetar a solução para que múltiplas instâncias da API possam ser executadas com segurança.
- Não manter estado indispensável somente em memória de processos; preferir recursos compartilhados externos.
- Configurar dependências externas por meio de variáveis de ambiente e fornecer valores de exemplo.

## Segurança e autenticação

- Proteger as rotas que exigirem autenticação por meio de tokens JWT.
- Utilizar segredo ou chave privada configurável por variável de ambiente, nunca fixada diretamente no código.
- Definir expiração para os tokens e validar assinatura, tipo de token e expiração.
- Implementar geração e validação de credenciais conforme os requisitos do cenário.
- Retornar `401 Unauthorized` para tokens ausentes, inválidos ou expirados e `403 Forbidden` quando o usuário não tiver permissão.
- Restringir operações de escrita e dados sensíveis aos usuários autorizados.
- Validar dados de entrada para impedir erros e usos inadequados da API.
- Não registrar senhas, segredos, tokens ou outras informações sensíveis nos logs.

## Logs

- Implementar um sistema simples de logs estruturados ou legíveis por linha.
- Registrar inicialização da aplicação, requisições relevantes, erros, falhas de autenticação e falhas em integrações externas.
- Incluir identificadores úteis para rastreamento de requisições, quando aplicável.
- Definir nível de log configurável por variável de ambiente.
- Garantir que as mensagens não exponham informações sensíveis.
- Tratar exceções esperadas com respostas controladas e registrar exceções inesperadas sem interromper indevidamente o serviço.

## Qualidade e testes

- Implementar testes automatizados para os principais fluxos, regras de negócio, validações e cenários de autenticação.
- Testar sucesso e falha, incluindo acesso sem token, token inválido e acesso negado.
- Quando aplicável, isolar dependências externas por meio de mocks ou fakes.
- Executar a aplicação localmente antes da entrega e corrigir erros verificáveis de inicialização, importação e testes.

## Entrega esperada

- Entregar uma API funcional e coerente com as especificações presentes no repositório.
- A documentação deve permitir configurar, executar e testar o projeto seguindo apenas o `README.md`.
- O código deve ser organizado, legível e adequado para manutenção futura.
- Alterar somente o necessário para implementar os requisitos descritos.

