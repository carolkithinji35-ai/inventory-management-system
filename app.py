from flask import Flask, jsonify, request
import requests

app = Flask(__name__)


# acts as our database for now
inventory = []
# acts as our auto-incrementing  key for items in the inventory
next_id = 1


@app.route('/inventory', methods=["GET", "POST"])
def inventory_handler():
    global next_id  # "global"  to keep track of the next id to assign to a new item
    if request.method == "GET":
        return jsonify(inventory)

    if request.method == "POST":
        item = request.get_json()

        if not item:
            return jsonify({"error": "No item data provided"}), 400

        # to assign each item a new id on post request, we will use the global variable next_id to assign a unique id to each item. After assigning the id, we will increment next_id by 1 for the next item.
        item["id"] = next_id
        next_id += 1

        inventory.append(item)

        return jsonify({
            "message": "Item added to inventory",
            "item": item
        }), 201


@app.route('/inventory/<int:item_id>', methods=["GET", "PATCH", "DELETE"])
def inventory_item_handler(item_id):
    item = next((item for item in inventory if item["id"] == item_id), None)

    if not item:
        return jsonify({"error": "Item not found"}), 404

    if request.method == "GET":
        return jsonify(item)

    if request.method == "PATCH":
        updated_item_data = request.get_json()
        if not updated_item_data:
            return jsonify({"error": "No update data provided"}), 400

        updated_item_data.pop("id", None)
        item.update(updated_item_data)
        return jsonify({
            "message": "Item updated",
            "item": item
        })

    if request.method == "DELETE":
        inventory.remove(item)
        return jsonify({"message": "Item deleted"})


# looking up an item using barcode from openfoodfacts API
@app.route("/lookup/<barcode>", methods=["GET"])
def lookup_item(barcode):
    url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
    headers = {
        "User-Agent": "InventoryManagementSystem/1.0 (+https://example.com)"
    }

    try:
        response = requests.get(url, timeout=5, headers=headers)

        if response.status_code != 200:
            return jsonify({
                "error": "Failed to fetch item from OpenFoodFacts",
                "status_code": response.status_code
            }), response.status_code

        item_data = response.json()

        # checking if the item exists in the OpenFoodFacts database
        if item_data.get("status") != 1:
            return jsonify({
                "error": "Item not found in OpenFoodFacts"
            }), 404

        item = item_data.get("product") or {}

        return jsonify({
            "barcode": item.get("code", "N/A"),
            "name": item.get("product_name", "N/A"),
            "brand": item.get("brands", "N/A"),
            "categories": item.get("categories", "N/A"),
            "inventory": item.get("quantity", "N/A"),
            "price": item.get("price", "N/A")

        })
    except ValueError:
        return jsonify({
            "error": "Invalid JSON response from OpenFoodFacts"
        }), 502
    except requests.RequestException as e:
        return jsonify({
            "error": "An error occurred while fetching item data",
            "details": str(e)
        }), 500


@app.route("/inventory/from-barcode/<barcode>", methods=["POST"])
def add_from_barcode(barcode):

    global next_id

    url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"

    headers = {
        "User-Agent": "InventoryManagementSystem/1.0 (+https://example.com)"
    }

    try:
        response = requests.get(url, timeout=5, headers=headers)
        data = response.json()

        if data.get("status") != 1:
            return jsonify({"error": "Item not found in OpenFoodFacts"}), 404

        product = data.get("product") or {}

        new_item = {
            "id": next_id,
            "barcode": barcode,
            "name": product.get("product_name", "N/A"),
            "brand": product.get("brands", "N/A"),
            "categories": product.get("categories", "N/A")
        }

        next_id += 1
        inventory.append(new_item)

        return jsonify({
            "message": "Item added from OpenFoodFacts",
            "item": new_item
        }), 201

    except requests.RequestException as e:
        return jsonify({
            "error": "Failed to fetch external data",
            "details": str(e)
        }), 500
    
    
if __name__ == '__main__':
    app.run(debug=True)
