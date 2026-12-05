# Slotbook

A scheduling dashboard for an advising desk. Staff can find a portfolio review or mock interview, reserve a 30-minute session for a guest, and reopen the slot when plans change.

![Slotbook showing upcoming sessions in Dhaka time, a reserved session and the booking form](docs/dashboard.png)

## Try the workflow

1. Search for **Portfolio review** to see Nadia Rahman's sessions. The schedule displays times in **Asia/Dhaka**.
2. Pick an available session, enter a guest name and reserve it. Search for the guest to find the booking.
3. Cancel the reservation. The session becomes available again and the database retains the cancelled booking.

## Run locally

Install Docker with Compose, clone this repository, and run the following from its root:

```sh
docker compose up --build
```

Open [the local dashboard](http://localhost:8002). The first start applies migrations and loads sample data. Run `docker compose down` to stop the services. The PostgreSQL volume keeps your changes between runs.

## How it works

The HTML and CSS dashboard uses vanilla JavaScript and Fetch to call a Django REST Framework API. PostgreSQL stores advisors, appointment slots and booking history.

Each slot belongs to an advisor. Booking locks the slot row, and a PostgreSQL conditional unique constraint permits one active booking per slot. Cancellation timestamps the booking so the same slot can be reserved again. The seed command generates sessions for the next three days.

| Endpoint | Behaviour |
| --- | --- |
| `GET /api/schedule/` | Lists future slots and their active reservations. |
| `POST /api/slots/{id}/bookings/` | Reserves an available future slot. Returns `201` on success or `409` if unavailable. |
| `DELETE /api/bookings/{id}/` | Cancels an active future reservation and returns `204`. |

Example JSON request body for a reservation:

```json
{"guest": "Demo Guest"}
```

## Tests

With the services running:

```sh
docker compose exec web python manage.py test desk
```

The API tests cover reservation conflicts, cancellation, rebooking, dashboard loading and repeatable seeding. The included Compose setup is a local single-operator demo with fictional data and no account login.
