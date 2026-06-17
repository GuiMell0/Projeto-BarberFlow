# Arquitetura do BarberFlow

## Visão geral

O BarberFlow usa uma arquitetura orientada a microsserviços com uma aplicação web principal e dois serviços auxiliares.

```txt
Cliente Browser
     |
     v
Booking Service  ---> Payment Service
     |
     +-----------> Notification Service
     |
     v
PostgreSQL
```

## Microsserviços

### Booking Service

Responsável por autenticação, catálogo de serviços, agendamento e interface web. É o serviço principal acessado pelo usuário.

### Payment Service

Responsável por processar pagamentos simulados. Implementa o padrão Strategy para permitir novos métodos de pagamento sem alterar o fluxo principal.

### Notification Service

Responsável por registrar notificações simuladas. Implementa Observer para permitir múltiplos canais de notificação.

## Arquitetura Limpa no Booking Service

A regra de dependência foi respeitada: camadas externas dependem das internas, mas o domínio não depende do Django.

```txt
bookings/domain           -> regras puras
bookings/application      -> casos de uso
bookings/infrastructure   -> banco e HTTP
bookings/web              -> forms, urls e views
```

## Decisões técnicas

- Django foi usado por ter autenticação, ORM, admin e templates integrados.
- Django Templates foram escolhidos para manter o projeto simples e suficiente para a prova.
- PostgreSQL foi configurado para produção e Docker.
- SQLite continua funcionando localmente, quando não houver `DATABASE_URL`.
- Docker Compose sobe todos os serviços juntos.
- Render Blueprint permite criar serviços e banco pelo GitHub.

## Fluxo de agendamento

1. Usuário faz login.
2. Usuário escolhe um serviço.
3. Usuário escolhe barbeiro, data e horário.
4. Sistema valida se o horário não está no passado.
5. Sistema valida se o slot está livre.
6. Sistema chama o Payment Service.
7. Sistema cria o agendamento.
8. Sistema aplica State para confirmar status.
9. Sistema chama o Notification Service.
10. Usuário vê a tela de sucesso.
