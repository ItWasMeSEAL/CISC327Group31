# Inventory Management System (IMS)

A small Flask REST API for tracking products, suppliers, and stock transactions.
Data is stored **in memory** (plain Python objects, no database) and is reset
every time the app restarts — this project is meant to run before you've
covered databases.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

The API runs at `http://127.0.0.1:5000`.

## Web UI

Open `http://127.0.0.1:5000/` in a browser for a basic HTML front end (plain
forms and tables, no JavaScript) to add/delete products and suppliers, and
record stock transactions:

| Page | Path |
|---|---|
| Home | `/` |
| Products | `/ui/products` |
| Suppliers | `/ui/suppliers` |
| Transactions | `/ui/transactions` |

This UI is separate from the JSON API below — it's there so you can see the
app working without a REST client, and calls the same in-memory store.

## Entities

- **Product**: `id, name, sku, unit_price, quantity_on_hand`
- **Supplier**: `id, name, contact_email`
- **Transaction**: `id, product_id, supplier_id, type (IN/OUT), quantity, transaction_date`

## JSON API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/products` | List all products |
| POST | `/products` | Create a product |
| GET | `/products/<id>` | Get one product |
| PUT | `/products/<id>` | Update a product |
| DELETE | `/products/<id>` | Delete a product |
| GET | `/products/<id>/stock-level` | Current quantity on hand |
| GET | `/suppliers` | List all suppliers |
| POST | `/suppliers` | Create a supplier |
| GET | `/suppliers/<id>` | Get one supplier |
| PUT | `/suppliers/<id>` | Update a supplier |
| DELETE | `/suppliers/<id>` | Delete a supplier |
| POST | `/transactions` | Record a stock movement (`product_id`, `type`: IN/OUT, `quantity`, optional `supplier_id`) |
| GET | `/transactions?product_id=&supplier_id=` | List transactions. Optionally filter by product ID, supplier ID, or both. When both are supplied, only transactions matching both IDs are returned. |
    Examples:
    - `/transactions` — return all transactions.
    - `/transactions?product_id=2` — return transactions for product 2.
    - `/transactions?supplier_id=1` — return transactions from supplier 1.
    - `/transactions?product_id=2&supplier_id=1` — return transactions matching both IDs.
| GET | `/transactions?product_id=&supplier_id=` | Look up transactions |
| GET | `/purchase-orders` | List purchase orders |
| POST | `/purchase-orders` | Create a pending order (`supplier_id`, `product_id`, `quantity_ordered`) |
| GET | `/purchase-orders/<id>` | Get one purchase order |
| PUT | `/purchase-orders/<id>/receive` | Receive an order, add its quantity to stock, and record an IN transaction |

## Tests

```bash
python -m pytest -v --ignore=tests/e2e
```


## Assignment 4: End-to-End Testing

### Prerequisites

- Python 3.12 (recommended)
- pip
- Playwright for Python
- Chromium
- Docker Engine or Docker Desktop

### Installing Dependencies

Install the required Python dependencies:

    python -m pip install -r requirements.txt

Install the Chromium browser:

    python -m playwright install chromium

### Running E2E Tests Locally

Start the Flask application:

    python run.py

In a separate terminal, run the E2E tests:

    python -m pytest tests/e2e -v --headed

The headed option allows the automated browser
interactions to be observed while the tests execute.

### E2E Test Scenarios

Adam:
- Successful outgoing stock transaction.
- Transaction using a nonexistent product ID.

Yuxuan:
- Successful incoming stock transaction.
- Adding a product with a required field missing.

Each test creates its own test data and does not
depend on data created by other tests.

### Building the Docker Image

From the inventory-management directory:

    docker build -t cisc327-a4 .

### Running the Docker Container

Stop the local Flask server before running Docker.

    docker run --rm --name cisc327-a4-container -p 5000:5000 cisc327-a4

The application is accessible at:

http://127.0.0.1:5000/

Port 5000 inside the container is mapped to port
5000 on the host computer.

### Running E2E Tests Against Docker

With the container running, execute:

    python -m pytest tests/e2e -v --headed

The same test files are used for local and Docker
testing without modification.

### Stopping the Docker Container

    docker stop cisc327-a4-container

Alternatively, press Ctrl+C in the terminal
running the container.

### Data Persistence

The application stores all data in memory.
Products, suppliers and transactions do not persist
after the application or container stops.

### Docker Hub

- Adam: [Docker Hub repository URL]
- Yuxuan: [emiyamumei/cisc327-a4-yuxuan](https://hub.docker.com/r/emiyamumei/cisc327-a4-yuxuan)

