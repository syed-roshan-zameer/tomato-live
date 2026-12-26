# Architecture

- Django + Django REST Framework expose JSON APIs.
- `accounts` owns the custom user model and role field.
- `orders` owns order lifecycle and idempotency records.
- `riders` stores rider capacity and latest GPS ping.
- `dispatch` selects the nearest online rider and issues expiring offers.
- `payments` verifies HMAC signatures and deduplicates provider events.
- `tracking` exposes a tracking snapshot and Server-Sent Events.
- `support` answers from authenticated order records only.

## Lifecycle
CREATED -> PAYMENT_PENDING -> READY -> DISPATCHING -> ASSIGNED -> PICKED_UP -> DELIVERED.
Cancellation is allowed from pre-delivery states as implemented in `orders/views.py`.
Payment success clears the payment gate. Rider acceptance checks payment, offer expiry,
rider capacity, and whether the order has already been assigned.

## Production hardening still required
Use PostgreSQL and Redis/Celery workers for durable asynchronous dispatch, database-level
locking/concurrency tests on PostgreSQL, a real routing service for ETA, robust SSE/pub-sub,
rate limiting, audit logging, and a provider-specific webhook contract.
