# ShopSphere — E-commerce Microservices

A runnable six-container e-commerce demo: static HTML/CSS/vanilla JS frontend, FastAPI gateway, and four independent FastAPI services. Each data-owning service has its own SQLite database and SQLAlchemy models.

## Start with Docker

Requirements: Docker Desktop with Compose enabled.

```bash
# from this directory
docker compose up --build
```

Open **http://localhost:3000**. The gateway is at http://localhost:8000/docs; service docs are available on ports 8001–8004 when running without Docker. Stop with `Ctrl+C`, or `docker compose down`. Persistent database volumes remain; `docker compose down -v` deletes demo data.

## Demo accounts and payment

- Admin email: `admin@shop.local`
- Admin password: `Admin123!`
- Customer: register an account on the website.
- Test payment: use card number `4242 4242 4242 4242`, any future expiry such as `12/30`, and any 3-digit CVV. Use a cardholder name.

This is a simulated payment flow, not a real payment processor. The service intentionally stores only cardholder name and last four digits; it never stores the full card number or CVV.

## Run without Docker

Requirements: Python 3.11 and pip. Open six terminals from the project root. Create a virtual environment per service if desired.

```bash
# In each backend service directory, run:
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port PORT --reload
```

Use these ports and environment variables (the defaults in each `config.py` work for local development):

| Terminal | Directory | Port |
|---|---|---:|
| 1 | `user-service` | 8001 |
| 2 | `product-service` | 8002 |
| 3 | `payment-service` | 8004 |
| 4 | `order-service` | 8003 |
| 5 | `api-gateway` | 8000 |
| 6 | `frontend` | 3000 |

Start the gateway after the four services. For local order-service calls, its defaults point to `http://localhost:8001`, `8002`, and `8004`. Start the frontend with `cd frontend && python -m http.server 3000`. The frontend config points to `http://localhost:8000`.

## Customer walkthrough

1. Open the site and register with your name, email, and password.
2. Log in. Your JWT is kept in browser local storage and sent as a Bearer token.
3. Browse or search products; open a product detail page and add a quantity to cart.
4. Open Cart, adjust quantities if needed, and select Checkout.
5. Enter the demo card details and submit. A successful payment marks the order `PAID`.
6. Open My Orders to see the order. Open its details or cancel it. Cancellation refunds the simulated payment and restores stock.
7. Log in as the admin account to see the Admin link. Admin can create, edit, delete products, and inspect all orders.

## Frontend pages

- `index.html`: searchable product catalogue
- `product.html`: product details and quantity selector
- `register.html`, `login.html`: account creation and login
- `cart.html`, `checkout.html`: browser cart and checkout/payment form
- `orders.html`, `order.html`: order list and order detail
- `profile.html`: current user's profile
- `admin.html`: product CRUD and all-order view

All pages share `css/styles.css` and `js/app.js`. The browser calls only the API gateway.

## API endpoints

All browser requests use `http://localhost:8000`. Send `Authorization: Bearer <JWT>` for protected endpoints.

### User service (gateway `/users`)
- `POST /users/register` — create CUSTOMER account
- `POST /users/login` — return JWT
- `GET /users/me` — current profile
- `GET /users/{id}` — profile (authenticated)
- `GET /users` — list users (ADMIN)

### Product service (gateway `/products`)
- `GET /products`, `GET /products/{id}` — public catalogue/detail
- `POST /products`, `PUT /products/{id}`, `DELETE /products/{id}` — ADMIN product management
- `PUT /products/{id}/stock` — internal stock decrement endpoint

### Order service (gateway `/orders`)
- `POST /orders` — authenticated checkout; creates order and calls payment service
- `GET /orders` — all orders (ADMIN)
- `GET /orders/user/{user_id}` — own orders; ADMIN may view any user
- `GET /orders/{id}` — own order detail (ADMIN may view all)
- `PUT /orders/{id}/cancel` — owner or ADMIN cancels; refunds and restores stock

### Payment service (gateway `/payments`)
- `POST /payments` — process simulated payment (internal service endpoint)
- `GET /payments/{id}`, `GET /payments/order/{order_id}` — payment lookup
- `POST /payments/{id}/refund` — simulated refund

## Architecture and notes

```text
Browser :3000 -> API Gateway :8000 -> user :8001
                                  -> product :8002
                                  -> order :8003 -> user/product/payment
                                  -> payment :8004
```

Each service owns its database. Service-to-service communication uses HTTP via `httpx`. The gateway proxies service paths and enables CORS for the static frontend. The demo uses a shared development JWT secret and internal-service token; change both before any deployment. For production, add TLS, secret management, rate limiting, migrations, inventory reservation/compensation, payment-provider integration, and stronger operational monitoring.
