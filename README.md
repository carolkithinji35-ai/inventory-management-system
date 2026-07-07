# Inventory Management System

## Project Overview

This project is a Flask-based inventory management system for a small retail company. It provides:

- A REST API for CRUD inventory operations
- External product lookup via OpenFoodFacts API
- A CLI interface to interact with the API
- Unit tests to validate core functionality

## Repository Contents

- `app.py` - Flask application with inventory endpoints and OpenFoodFacts integration
- `inventory_cli.py` - Interactive CLI for managing inventory and importing products
- `tests/test_app.py` - Pytest test suite for API and external lookup behavior
- `requirements.txt` - Python dependencies for running the app and tests

## Installation & Setup

1. Create and activate a Python virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the API

Start the Flask app:

```bash
export FLASK_APP=app.py
flask run
```

The API will be available at `http://127.0.0.1:5000`.

## API Endpoints

- `GET /inventory` — list all inventory items
- `POST /inventory` — add a new inventory item
- `GET /inventory/<id>` — get item details by ID
- `PATCH /inventory/<id>` — update one or more item fields (e.g. `price`, `stock`)
- `DELETE /inventory/<id>` — remove an item
- `GET /lookup/<barcode>` — fetch product details from OpenFoodFacts
- `POST /inventory/from-barcode/<barcode>` — import an item into inventory using OpenFoodFacts data

### Example API payload for POST /inventory

```json
{
  "name": "Milk",
  "price": 2.5,
  "stock": 10,
  "brand": "DairyCo",
  "categories": "Beverages",
  "barcode": "123456789"
}
```

## CLI Usage

Run the CLI with:

```bash
python3 inventory_cli.py
```

The interactive menu supports:

- View all inventory items
- View item details by ID
- Add a new inventory item manually
- Update item price or stock
- Find an item on OpenFoodFacts by barcode
- Find and add an item from OpenFoodFacts directly into inventory
- Delete an item

## Running Tests

Run the test suite with:

```bash
pytest -q
```

## Notes

- The inventory data is stored in-memory and resets when the server restarts.
- The app uses a `User-Agent` header when querying OpenFoodFacts to avoid 403 responses.
- Tests mock the external OpenFoodFacts requests and exercise key API flows.

## Improvements

- Replace in-memory inventory with a persistent database (SQLite or PostgreSQL).
- Add API-level validation with schemas (e.g. Marshmallow or Pydantic).
- Add user authentication and admin access control.
- Add better CLI argument support for non-interactive scripts.
- Add GitHub Actions CI to run tests automatically on push.

## Author

Caroline Kithinji


