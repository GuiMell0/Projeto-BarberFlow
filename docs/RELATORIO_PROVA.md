# Relatório Técnico — BarberFlow

## Descrição do problema

Barbearias que realizam agendamentos por mensagens e ligações podem sofrer com conflitos de horário, falta de histórico, dificuldade para confirmar atendimentos e perda de organização. O BarberFlow propõe uma solução web para centralizar a jornada do cliente: login, escolha de serviço, seleção de data/horário e confirmação.

## Solução proposta

O sistema é uma aplicação web responsiva, com aparência de aplicativo mobile, desenvolvida em Django. A solução utiliza microsserviços para separar agendamento, pagamento e notificação.

## Divisão em microsserviços

- Booking Service: interface web e regras de agendamento.
- Payment Service: processamento simulado de pagamentos.
- Notification Service: registro de notificações simuladas.

## Arquitetura Limpa

A aplicação principal foi organizada em camadas:

- Domain: entidades, políticas, estados e contratos.
- Application: casos de uso.
- Infrastructure: banco de dados e gateways HTTP.
- Web: views, forms e templates.

Essa separação evita que regras de negócio fiquem presas ao framework.

## SOLID

- SRP: cada classe tem uma responsabilidade única.
- OCP: novas estratégias de pagamento podem ser adicionadas sem alterar o processador.
- LSP: estratégias concretas substituem a abstração `PaymentStrategy`.
- ISP: interfaces de repositório são pequenas e específicas.
- DIP: casos de uso dependem de abstrações.

## Design Patterns

- Strategy: métodos de pagamento.
- State: status do agendamento.
- Factory Method: criação de agendamentos.
- Observer: envio de notificações.
- Facade: simplificação do fluxo para a camada web.

## Clean Code

O código usa nomes descritivos, funções pequenas, DTOs, separação de camadas e baixa duplicação. As views não concentram regra de negócio.

## TDD

Foram criados testes automatizados para regras de agendamento, conflitos, pagamentos e notificações. Os testes podem ser executados com `python manage.py test` em cada serviço.

## BDD

Os cenários de comportamento estão nas pastas `features/`, escritos em português com Behave.

## Docker

O projeto possui Dockerfile por serviço e `docker-compose.yml` na raiz, permitindo subir todo o ambiente com:

```bash
docker compose up --build
```

## Deploy

O arquivo `render.yaml` configura os serviços para deploy no Render. Após publicar, o link do sistema deve ser inserido abaixo:

```txt
Link publicado: https://barberflow-booking.onrender.com/login/
```

## Justificativa técnica

Django foi escolhido por entregar rapidamente autenticação, banco, templates e admin. A arquitetura limpa aumenta a manutenibilidade. Microsserviços demonstram separação de domínios. Docker garante portabilidade. Render facilita a hospedagem com integração ao GitHub.
