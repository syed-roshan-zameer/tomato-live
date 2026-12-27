# Architecture

## System Overview

Tomato Live is a Django REST Framework backend for food ordering and delivery. It exposes authenticated REST APIs and uses PostgreSQL in deployment.

## Application Modules

- `accounts`: Custom user model, authentication, roles, and evaluation actor creation.
- `restaurants`: Restaurant records and related API endpoints.
- `orders`: Order creation, lifecycle transitions, and idempotency records.
- `riders`: Rider profiles, capacity, availability, and latest GPS location.
- `dispatch`: Nearest eligible rider selection, expiring offers, and offer acceptance.
- `payments`: HMAC-SHA256 webhook verification and payment event deduplication.
- `tracking`: Order tracking snapshots and Server-Sent Events.
- `support`: Authenticated, order-grounded, rule-based customer support.

## Order Lifecycle

`CREATED -> PAYMENT_PENDING -> READY -> DISPATCHING -> ASSIGNED -> PICKED_UP -> DELIVERED`

Cancellation is controlled by the transition rules in `orders/views.py`.

Payment confirmation clears the payment gate. Rider acceptance checks payment status, offer expiry, rider capacity, and whether the order has already been assigned.

## Dispatch and Tracking

Dispatch currently selects an eligible online rider using location and availability data and creates a time-limited offer.

Dispatch is synchronous. Durable background queue processing and stronger concurrency validation remain future improvements.

The tracking API returns order status and available rider location information. The current ETA is a basic placeholder rather than a real routing-service calculation.

The SSE endpoint uses bounded polling. Production deployment would benefit from dedicated asynchronous event infrastructure.

## Customer Support

Support responses are generated using backend order records and predefined rules. The endpoint does not currently integrate an external AI model.

Delay classification is based on elapsed order time and is not a prediction from a live routing service.

## Production Hardening

Further engineering work includes:

- Durable asynchronous dispatch using Redis/Celery workers.
- PostgreSQL concurrency and simultaneous-request testing.
- Real routing-service integration for ETA.
- Production-grade real-time tracking and event delivery.
- Rate limiting and audit logging.
- Provider-specific payment webhook integration and additional security testing.