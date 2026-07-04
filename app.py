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


if __name__ == '__main__':
    app.run(debug=True)
