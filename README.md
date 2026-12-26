# Tomato Live Backend

A Django REST Framework backend starter for the Tomato Live backend challenge.

## Features implemented in this baseline
- JWT authentication and role field
- Customer order creation with `Idempotency-Key`
- Legal order status transition checks
- Rider location updates and 60-second online status
- Nearest eligible rider offer creation with 30-second expiry
- Capacity-checked offer acceptance
- HMAC-SHA256 payment webhook with event deduplication
- Order tracking JSON and a basic Server-Sent Events endpoint
- Order-grounded support responses
- OpenAPI/Swagger at `/docs/`

## Setup (Windows PowerShell)
```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
Copy-Item .env.example .env
python -m pip install -r requirements.txt
python manage.py makemigrations accounts restaurants riders orders dispatch payments
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/docs/`.

## Authentication
Register at `POST /api/accounts/register/`, then obtain a JWT at
`POST /api/auth/token/` using username and password. Send `Authorization: Bearer <access>`.

## Key endpoints
- `POST /api/orders/` with `Idempotency-Key`
- `GET /api/orders/<uuid>/`
- `POST /api/orders/<uuid>/status`
- `POST /api/riders/<id>/location`
- `POST /api/dispatch/riders/<id>/offers`
- `POST /api/dispatch/riders/<id>/offers/<offer_uuid>/accept`
- `POST /api/dispatch/orders/<uuid>/start`
- `POST /api/payments/webhook`
- `GET /api/tracking/orders/<uuid>/track`
- `GET /api/tracking/orders/<uuid>/events` (SSE)
- `POST /api/support/ask`
- `POST /api/eval/actors`

## Webhook signature
Send `X-Webhook-Signature` containing the lowercase hex HMAC-SHA256 digest
of the exact raw request body, signed with `PAYMENT_WEBHOOK_SECRET`.
The default challenge secret is for local challenge testing only.

## Important engineering notes
This is a runnable challenge baseline, not a claim of production readiness.
Before submission, test all challenge-specific request/response contracts against
the official evaluator. The SSE endpoint is a bounded polling stream; production
deployment should use a proper async/event infrastructure. Dispatch task queuing,
provider routing ETA, and a live external LLM integration need deployment-specific
wiring. Never commit `.env` or real secrets.
