# BarberFlow — Sistema Web de Agendamento para Barbearias

Projeto completo em **Python + Django**, com interface web responsiva mobile-first, arquitetura limpa, microsserviços, padrões de projeto, TDD, BDD, Docker e configuração para deploy no Render.

> Tema: barbearia com agendamento online, escolha de serviço, seleção de barbeiro, horário e confirmação.

---

## 1. Problema escolhido

Barbearias pequenas e médias ainda dependem muito de mensagens soltas no WhatsApp, ligações e anotações manuais. Isso gera conflitos de horário, perda de clientes, ausência de histórico e dificuldade para confirmar atendimentos.

O **BarberFlow** resolve esse problema com uma aplicação web simples e profissional, onde o cliente cria cadastro, faz login com email e senha, escolhe o serviço, seleciona barbeiro, data e horário, visualiza os detalhes e confirma o agendamento.

---

## 2. Funcionalidades entregues

- Cadastro de usuário com nome de usuário, email e senha.
- Redirecionamento automático para a home após cadastro.
- Login com email e senha cadastrados.
- Página inicial com escolha de serviço.
- Tela de agendamento com barbeiro, data, horário e observações.
- Tela de detalhes do serviço escolhido e confirmação.
- Registro do agendamento no banco.
- Validação de horário no passado.
- Validação de conflito de agenda para evitar dois clientes no mesmo barbeiro/horário.
- Integração HTTP entre microsserviços.
- Pagamento simulado via microsserviço de pagamentos.
- Notificação simulada via microsserviço de notificações.
- Painel admin do Django.
- Seed de dados demo.
- Testes TDD.
- Cenários BDD em português.
- Docker Compose.
- Blueprint `render.yaml` para Render.

---

## 3. Credenciais demo

Após rodar o seed:

```txt
Email: guilherme@example.com
Senha: barberflow123
```

---

## 4. Páginas principais

| Página | Rota | Descrição |
|---|---|---|
| Cadastro | `/cadastro/` | Criação de conta com nome de usuário, email e senha |
| Login | `/login/` | Entrada do usuário com email e senha |
| Escolher serviço | `/servicos/` | Home principal com lista de serviços disponíveis |
| Agendamento | `/servicos/<slug>/agendar/` | Escolha de barbeiro, data e horário |
| Confirmação | `/confirmar/` | Detalhes do serviço e confirmação |
| Sucesso | `/agendamento/sucesso/<id>/` | Comprovante do agendamento |
| Admin | `/admin/` | Administração dos cadastros |

---

## 5. Divisão em microsserviços

O projeto foi dividido em 3 serviços independentes:

```txt
services/
├── booking_service/        # Interface web + regras de agendamento
├── payment_service/        # Processamento de pagamento simulado
└── notification_service/   # Envio de notificações simuladas
```

| Microsserviço | Stack | Responsabilidade |
|---|---|---|
| Booking Service | Django + templates | Cadastro, login por email, catálogo, agendamento, regras de negócio e interface web |
| Payment Service | Django API JSON | Simula pagamento usando Strategy |
| Notification Service | Django API JSON | Simula envio de confirmação usando Observer |
| PostgreSQL | Banco | Banco principal em Docker/Render para o Booking Service |

---

## 6. Arquitetura Limpa

O `booking_service` separa regras de negócio dos detalhes do Django:

```txt
bookings/
├── domain/                 # Entidades, políticas, estados e contratos
│   ├── entities.py
│   ├── factories.py
│   ├── policies.py
│   ├── repositories.py
│   └── states.py
├── application/            # Casos de uso e DTOs
│   ├── dtos.py
│   └── use_cases.py
├── infrastructure/         # Implementações concretas
│   ├── django_repositories.py
│   └── gateways.py
├── web/                    # Camada de interface
│   ├── forms.py
│   ├── urls.py
│   └── views.py
├── models.py               # Modelos Django
├── admin.py
└── tests.py
```

A regra de negócio fica em `domain/` e `application/`. O Django ORM, HTTP e templates ficam nas camadas externas.

---

## 7. SOLID aplicado

| Princípio | Aplicação no código |
|---|---|
| SRP | `BookingPolicy` só valida regras; `RequestsPaymentGateway` só chama pagamento; `DjangoAppointmentRepository` só persiste dados. |
| OCP | Novos métodos de pagamento entram criando novas estratégias, sem alterar o processador principal. |
| LSP | `PixPaymentStrategy`, `CreditCardPaymentStrategy` e `PayAtShopStrategy` substituem `PaymentStrategy`. |
| ISP | Repositórios foram separados em leitura de catálogo, leitura de barbeiros e escrita/leitura de agendamentos. |
| DIP | `CreateAppointmentUseCase` depende de interfaces/abstrações, não do Django ORM direto. |

---

## 8. Design Patterns usados 

### 1. Strategy

Local: `services/payment_service/payments/domain/strategies.py`

Define algoritmos de pagamento intercambiáveis: Pix, Cartão e Pagamento no Local.

### 2. State

Local: `services/booking_service/bookings/domain/states.py`

Controla transições de status do agendamento: `pending`, `paid`, `confirmed`, `cancelled`.

### 3. Factory Method

Local: `services/booking_service/bookings/domain/factories.py`

Cria entidades de agendamento de forma centralizada e padronizada.

### 4. Observer

Local: `services/notification_service/notifications/domain/observers.py`

Quando uma notificação é disparada, múltiplos observers podem reagir ao evento: log, e-mail simulado e auditoria.

### 5. Facade

Local: `services/booking_service/bookings/application/use_cases.py`

`BookingFlowFacade` simplifica o acesso da camada web aos casos de uso.

---

## 9. Evidências de Clean Code

- Nomes descritivos.
- Funções pequenas e com responsabilidade única.
- Separação entre camada web, aplicação, domínio e infraestrutura.
- DTOs para entrada e saída dos casos de uso.
- Validações centralizadas.
- Dependências externas isoladas em gateways.
- Testes cobrindo regra de negócio.
- Sem lógica pesada dentro das views.

---

## 10. Cadastro e login

O fluxo de autenticação funciona assim:

1. O usuário acessa `/cadastro/`.
2. Informa nome de usuário, email, senha e confirmação de senha.
3. O sistema valida se o nome de usuário e o email ainda não existem.
4. A senha é salva com o sistema seguro de hashing do Django.
5. Após cadastrar, o usuário já entra automaticamente no sistema e é redirecionado para `/servicos/`, que é a home principal.
6. Depois disso, o login passa a ser feito em `/login/` usando o email cadastrado e a senha.

Arquivos principais dessa implementação:

```txt
services/booking_service/bookings/web/forms.py          # UserRegistrationForm e EmailAuthenticationForm
services/booking_service/bookings/web/views.py          # view register
services/booking_service/bookings/web/urls.py           # rota /cadastro/
services/booking_service/bookings/templates/bookings/   # login.html e register.html
services/booking_service/bookings/tests.py              # testes de cadastro e login por email
```

---

## 11. Como rodar localmente sem Docker

Entre no serviço principal:

```bash
cd services/booking_service
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Acesse:

```txt
http://127.0.0.1:8000
```

Para rodar os outros serviços localmente, abra outros terminais:

```bash
cd services/payment_service
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8001
```

```bash
cd services/notification_service
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8002
```

No `.env` do `booking_service`, use:

```env
PAYMENT_API_URL=http://127.0.0.1:8001/api/payments/process/
NOTIFICATION_API_URL=http://127.0.0.1:8002/api/notifications/send/
```

---

## 12. Como rodar com Docker

Na raiz do projeto:

```bash
docker compose up --build
```

Depois acesse:

```txt
http://localhost:8000
```

Comandos úteis:

```bash
docker compose exec booking python manage.py migrate
docker compose exec booking python manage.py seed_demo
docker compose exec booking python manage.py test bookings
docker compose exec payment python manage.py test payments
docker compose exec notification python manage.py test notifications
```

---

## 13. Testes TDD

### Booking Service

```bash
cd services/booking_service
python manage.py test bookings
```

Testes incluídos:

- Rejeita data/hora no passado.
- Rejeita conflito de agenda.
- Cria agendamento válido.
- Confirma transição de estado.
- Valida Factory Method.
- Valida Facade.
- Valida cadastro de usuário.
- Valida login com email e senha cadastrados.

### Payment Service

```bash
cd services/payment_service
python manage.py test payments
```

Testes incluídos:

- Pagamento PIX.
- Pagamento cartão.
- Pagamento no local.
- Método inválido.
- Endpoint JSON.

### Notification Service

```bash
cd services/notification_service
python manage.py test notifications
```

Testes incluídos:

- Observer com múltiplos inscritos.
- Endpoint de notificação.
- Criação de log.

---

## 14. Cenários BDD

Cenários escritos em português dentro das pastas `features/`.

### Rodar BDD do Booking

```bash
cd services/booking_service
python -m behave features
```

### Rodar BDD do Payment

```bash
cd services/payment_service
python -m behave features
```

### Rodar BDD do Notification

```bash
cd services/notification_service
python -m behave features
```

---

## 15. Deploy no Render

O projeto já possui:

- `render.yaml`
- `Dockerfile` por serviço
- `build.sh` por serviço
- suporte a `DATABASE_URL`
- `gunicorn`
- `whitenoise`
- `ALLOWED_HOSTS`
- variáveis de ambiente

A documentação passo a passo está em:

```txt
docs/DEPLOY_RENDER.md
```

Depois do deploy, substitua este trecho pelo link real:

```txt
Link publicado: https://barberflow-booking.onrender.com
```

---

## 16. Justificativa técnica resumida

O Django foi escolhido por permitir construir rapidamente uma aplicação web completa com autenticação, ORM, templates e admin. A arquitetura limpa foi usada para manter as regras de negócio desacopladas do framework. Os microsserviços separam responsabilidades e simulam uma arquitetura escalável. O Docker garante ambiente reproduzível. O Render simplifica a publicação em nuvem com integração ao GitHub.

---

## 17. Estrutura geral

```txt
barberflow_projeto_completo/
├── docs/
│   ├── ARQUITETURA.md
│   ├── DEPLOY_RENDER.md
│   └── RELATORIO_PROVA.md
├── services/
│   ├── booking_service/
│   ├── payment_service/
│   └── notification_service/
├── docker-compose.yml
├── render.yaml
├── .env.example
└── README.md
```


---

## Deploy no Render com `render.yaml`

O projeto agora está pronto para deploy por Blueprint no Render usando o arquivo `render.yaml` na raiz do repositório.

### O que o Blueprint cria

- `barberflow-booking`: serviço principal Django com interface web, cadastro, login e agendamento.
- `barberflow-payment`: microsserviço de pagamentos.
- `barberflow-notification`: microsserviço de notificações.
- `barberflow-booking-db`: banco PostgreSQL do serviço principal.
- `barberflow-payment-db`: banco PostgreSQL do serviço de pagamentos.
- `barberflow-notification-db`: banco PostgreSQL do serviço de notificações.

### Arquivos usados pelo Render

Cada microsserviço possui seu próprio `build.sh`, porque cada um tem seu próprio `manage.py` e seu próprio `requirements.txt`:

```txt
services/booking_service/build.sh
services/payment_service/build.sh
services/notification_service/build.sh
render.yaml
```

No Render, o `render.yaml` usa `rootDir` para entrar automaticamente na pasta correta de cada microsserviço antes de rodar os comandos. Assim, o Render não se perde com os vários `manage.py`.

### Passo a passo para publicar

1. Suba o projeto para um repositório no GitHub.
2. Acesse o Render.
3. Clique em **New +**.
4. Escolha **Blueprint**.
5. Conecte o repositório do projeto.
6. Confirme que o Render detectou o arquivo `render.yaml` na raiz.
7. Clique em **Apply/Deploy Blueprint**.
8. Aguarde o build dos três serviços e dos bancos PostgreSQL.

Quando terminar, o site principal ficará disponível em:

```txt
https://barberflow-booking.onrender.com
```

### Comandos executados automaticamente

O serviço principal executa:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput
python manage.py seed_demo
```

Os microsserviços de pagamento e notificação executam:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput
```

### Login demo após o deploy

O comando `seed_demo` cria dados iniciais no serviço principal. Depois do deploy, você pode entrar com:

```txt
Email: admin@example.com
Senha: admin123
```

ou criar uma conta nova pela tela de cadastro.

### Observação importante

Os nomes dos serviços no `render.yaml` foram definidos como:

```txt
barberflow-booking
barberflow-payment
barberflow-notification
```

Se esses nomes já estiverem ocupados na sua conta Render, o Render pode criar URLs com sufixo. Se isso acontecer, atualize as variáveis `PAYMENT_API_URL` e `NOTIFICATION_API_URL` no serviço `barberflow-booking` para apontar para as URLs reais dos dois microsserviços.
