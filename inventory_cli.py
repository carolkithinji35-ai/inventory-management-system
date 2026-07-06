import json
import requests
import sys

BASE_URL = "http://127.0.0.1:5000"


def print_success(message):
    print(f"✓ {message}")


def print_error(message):
    print(f"✗ Error: {message}", file=sys.stderr)


def print_json(data):
    print(json.dumps(data, indent=2))


def make_request(method, endpoint, data=None):
    """Make API request with error handling"""
    url = f"{BASE_URL}{endpoint}"
    try:
        if method == "GET":
            response = requests.get(url, timeout=5)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=5)
        elif method == "PATCH":
            response = requests.patch(url, json=data, timeout=5)
        elif method == "DELETE":
            response = requests.delete(url, timeout=5)
        else:
            print_error(f"unsupported method: {method}")
            return None

        if response.status_code >= 400:
            error_data = response.json()
            error_msg = error_data.get("error") or error_data.get(
                "message") or f"HTTP {response.status_code}"
            print_error(error_msg)
            return None

        return response.json()

    except requests.exceptions.Timeout:
        print_error("API request timed out. Is the server running?")
        return None
    except requests.exceptions.ConnectionError:
        print_error(f"Failed to connect to API at {BASE_URL}")
        return None
    except requests.exceptions.RequestException as e:
        print_error(f"API request failed: {e}")
        return None
    except ValueError:
        print_error("Invalid JSON response from API")
        return None


def validate_positive_number(value_str, label):
    """Validate and convert positive number input"""
    try:
        value = float(value_str)
        if value < 0:
            print_error(f"{label} must be zero or greater")
            return None
        return value
    except ValueError:
        print_error(f"{label} must be a valid number")
        return None


def validate_positive_int(value_str, label):
    """Validate and convert positive integer input"""
    try:
        value = int(value_str)
        if value <= 0:
            print_error(f"{label} must be greater than 0")
            return None
        return value
    except ValueError:
        print_error(f"{label} must be a valid integer")
        return None


def menu():
    #  display main menu options
    print("INVENTORY MANAGEMENT CLI".center(50))

    print("1. View all inventory items")
    print("2. View inventory item details")
    print("3. Add new inventory item")
    print("4. Update item (price or stock)")
    print("5. Find item on OpenFoodFacts API")
    print("6. Find and add item from OpenFoodFacts API")
    print("7. Delete item")
    print("0. Exit")
    print("="*50)


def view_all_inventory():
    """Display all inventory items"""
    result = make_request("GET", "/inventory")
    if result:
        if isinstance(result, list) and len(result) == 0:
            print("Inventory is empty")
        else:
            print_json(result)


def view_item_details():
    """Display details for a specific inventory item"""
    item_id_str = input("Enter item ID: ").strip()
    item_id = validate_positive_int(item_id_str, "Item ID")
    if item_id is None:
        return

    result = make_request("GET", f"/inventory/{item_id}")
    if result:
        print_json(result)


def add_item():
    """Add a new item to inventory"""

    name = input("Item name: ").strip()
    if not name:
        print_error("Item name cannot be empty")
        return

    brand = input("Brand: ").strip()
    if not brand:
        brand = "N/A"

    categories = input("Categories: ").strip()
    if not categories:
        categories = "N/A"

    price_str = input("Price: ").strip()
    price = validate_positive_number(price_str, "Price")
    if price is None:
        return

    stock_str = input("Stock quantity: ").strip()
    stock = validate_positive_int(stock_str, "Stock")
    if stock is None:
        return

    data = {
        "name": name,
        "brand": brand,
        "categories": categories,
        "price": price,
        "stock": stock
    }

    result = make_request("POST", "/inventory", data)
    if result:
        print_success("Item added to inventory")
        print_json(result)


def update_item():
    """Update item price or stock level"""
    item_id_str = input("Enter item ID: ").strip()
    item_id = validate_positive_int(item_id_str, "Item ID")
    if item_id is None:
        return

    update_data = {}

    price_input = input("New price (leave blank to skip): ").strip()
    if price_input:
        price = validate_positive_number(price_input, "Price")
        if price is None:
            return
        update_data["price"] = price

    stock_input = input("New stock quantity (leave blank to skip): ").strip()
    if stock_input:
        stock = validate_positive_int(stock_input, "Stock")
        if stock is None:
            return
        update_data["stock"] = stock

    if not update_data:
        print_error(
            "No fields to update. Please provide at least price or stock.")
        return

    result = make_request("PATCH", f"/inventory/{item_id}", update_data)
    if result:
        print_success("Item updated successfully")
        print_json(result)


def lookup_item_on_api():
    """Find item on OpenFoodFacts API"""
    barcode = input("Enter barcode: ").strip()
    if not barcode:
        print_error("Barcode cannot be empty")
        return

    result = make_request("GET", f"/lookup/{barcode}")
    if result:
        print_success("Item found on OpenFoodFacts")
        print_json(result)


def add_item_from_barcode():
    """Lookup barcode and add the found item to inventory"""
    barcode = input("Enter barcode: ").strip()
    if not barcode:
        print_error("Barcode cannot be empty")
        return

    result = make_request("GET", f"/lookup/{barcode}")
    if not result:
        return

    print_json(result)
    confirm = input("Add this item to inventory? (yes/no): ").strip().lower()
    if confirm not in ["yes", "y"]:
        print("Item not added")
        return

    price_str = input("Price: ").strip()
    price = validate_positive_number(price_str, "Price")
    if price is None:
        return

    stock_str = input("Stock quantity: ").strip()
    stock = validate_positive_int(stock_str, "Stock")
    if stock is None:
        return

    payload = {
        "name": result.get("name", "N/A"),
        "brand": result.get("brand", "N/A"),
        "categories": result.get("categories", "N/A"),
        "barcode": result.get("barcode", barcode),
        "price": price,
        "stock": stock
    }

    created = make_request("POST", "/inventory", payload)
    if created:
        print_success("Item added to inventory")
        print_json(created)


def delete_item():
    """Delete item from inventory"""
    item_id_str = input("Enter item ID: ").strip()
    item_id = validate_positive_int(item_id_str, "Item ID")
    if item_id is None:
        return

    confirm = input(
        f"Are you sure you want to delete item {item_id}? (yes/no): ").strip().lower()
    if confirm not in ["yes", "y"]:
        print("Deletion cancelled")
        return

    result = make_request("DELETE", f"/inventory/{item_id}")
    if result:
        print_success("Item deleted successfully")
        print_json(result)


def main():
    """Main CLI loop"""
    while True:
        menu()
        choice = input("\nSelect option: ").strip()

        if choice == "1":
            view_all_inventory()
        elif choice == "2":
            view_item_details()
        elif choice == "3":
            add_item()
        elif choice == "4":
            update_item()
        elif choice == "5":
            lookup_item_on_api()
        elif choice == "6":
            add_item_from_barcode()
        elif choice == "7":
            delete_item()
        elif choice == "0":
            print_success("Goodbye! come again soon😊")
            break
        else:
            print_error("Invalid option. Please select 0-7")


if __name__ == "__main__":
    main()
