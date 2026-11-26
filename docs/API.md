# API reference

Generated from each service's OpenAPI schema (`docs/api/*.openapi.json`), produced by FastAPI from the code itself.
Interactive docs: run a service and open `/docs` on its port (inside the Compose network), or load the JSON into Swagger Editor.

All paths are reached through the ALB (locally: http://localhost:8080). Protected endpoints require `Authorization: Bearer <JWT>` from `POST /api/auth/login`.

## user-service

| Method | Path | Summary | Success | Auth |
|---|---|---|---|---|
| GET | `/api/users/health` | Health | 200 | none |
| GET | `/health` | Health | 200 | none |
| POST | `/api/users` | Register | 201 | none |
| POST | `/api/auth/login` | Login | 200 | none |
| GET | `/api/users/{user_id}` | Get User | 200 | JWT |
| PUT | `/api/users/{user_id}` | Update User | 200 | JWT |
| DELETE | `/api/users/{user_id}` | Delete User | 204 | JWT |

## booking-service

| Method | Path | Summary | Success | Auth |
|---|---|---|---|---|
| GET | `/api/bookings/health` | Health | 200 | none |
| GET | `/health` | Health | 200 | none |
| POST | `/api/slots` | Create Slot | 201 | JWT |
| GET | `/api/slots` | List Slots | 200 | JWT |
| DELETE | `/api/slots/{slot_id}` | Delete Slot | 204 | JWT |
| GET | `/api/bookings` | List Bookings | 200 | JWT |
| POST | `/api/bookings` | Create Booking | 201 | JWT |
| GET | `/api/bookings/{booking_id}` | Get Booking | 200 | JWT |
| PUT | `/api/bookings/{booking_id}` | Update Booking | 200 | JWT |
| DELETE | `/api/bookings/{booking_id}` | Cancel Booking | 200 | JWT |
| PATCH | `/api/bookings/{booking_id}/status` | Set Booking Status | 200 | JWT |

## notification-service

| Method | Path | Summary | Success | Auth |
|---|---|---|---|---|
| GET | `/api/notifications/health` | Health | 200 | none |
| GET | `/health` | Health | 200 | none |
| POST | `/api/notifications` | Create Notification | 201 | internal key |
| GET | `/api/notifications` | My Notifications | 200 | JWT |
| PATCH | `/api/notifications/{note_id}/read` | Mark Read | 200 | JWT |
| DELETE | `/api/notifications/{note_id}` | Delete Notification | 204 | JWT |
