# Deploy no Render - BarberFlow

Este projeto está pronto para deploy no Render usando **Blueprint**, com o arquivo `render.yaml` na raiz do repositório.

## Estratégia usada

O projeto é um monorepo com três microsserviços Django:

| Serviço | Pasta | Função |
|---|---|---|
| barberflow-booking | `services/booking_service` | Site principal, cadastro, login, catálogo e agendamento |
| barberflow-payment | `services/payment_service` | API de processamento de pagamento fictício |
| barberflow-notification | `services/notification_service` | API de notificação fictícia |

Cada serviço possui seu próprio `build.sh`, `requirements.txt` e `manage.py`. O `render.yaml` resolve isso usando `rootDir`, apontando cada serviço para sua pasta correta.

## Como fazer o deploy

1. Envie o projeto para o GitHub.
2. Acesse o Render.
3. Clique em **New +**.
4. Escolha **Blueprint**.
5. Selecione o repositório.
6. Confirme o arquivo `render.yaml`.
7. Clique em **Apply** ou **Deploy Blueprint**.

O Render irá criar automaticamente:

- 3 Web Services Python;
- 3 bancos PostgreSQL;
- variáveis de ambiente;
- secrets com `generateValue`;
- build e start commands;
- health checks em `/health/`.

## URL principal

Após o deploy, o site principal ficará em:

```txt
https://barberflow-booking.onrender.com
```

## Comandos usados pelo Render

### Booking Service

```bash
./build.sh
```

Internamente esse script executa:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput
python manage.py seed_demo
```

### Payment e Notification Services

```bash
./build.sh
```

Internamente esses scripts executam:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput
```

## Variáveis principais

O `render.yaml` já define:

```txt
DJANGO_SECRET_KEY
DEBUG=False
ALLOWED_HOSTS=.onrender.com,localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=https://*.onrender.com
DATABASE_URL
PAYMENT_API_URL
NOTIFICATION_API_URL
```

## Atenção às URLs dos microsserviços

O serviço principal chama:

```txt
https://barberflow-payment.onrender.com/api/payments/process/
https://barberflow-notification.onrender.com/api/notifications/send/
```

Se o Render gerar URLs diferentes, atualize as variáveis `PAYMENT_API_URL` e `NOTIFICATION_API_URL` no painel do serviço `barberflow-booking`.

## Login demo

Após o primeiro deploy, o `seed_demo` cria:

```txt
Email: admin@example.com
Senha: admin123
```

Também é possível criar uma conta nova pela tela de cadastro.
