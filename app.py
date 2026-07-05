from flask import Flask, jsonify, request
import requests

app = Flask(__name__)


# acts as our database for now
inventory = []
# acts as our auto-incrementing  key for items in the inventory
next_id = 1


@app.route('/inventory', methods=["GET", "POST"])
def inventory_handler():
    global next_id
    if request.method == "GET":
        return jsonify(inventory)
    
    if request.method == "POST":
        item = request.get_json()

        if not item:
            return jsonify({"error": "No item data provided"}), 400
        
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

if __name__ == '__main__':
    app.run(debug=True)
