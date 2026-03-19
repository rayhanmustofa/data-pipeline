import json
from flask import Flask, jsonify, request

app = Flask(__name__)

# Load customer data at startup
with open("data/customers.json") as f:
    CUSTOMERS = json.load(f)

CUSTOMERS_BY_ID = {c["customer_id"]: c for c in CUSTOMERS}


@app.route("/api/health")
def health():
    return jsonify({"status": "healthy"})


@app.route("/api/customers")
def list_customers():
    page = request.args.get("page", 1, type=int)
    limit = request.args.get("limit", 10, type=int)

    start = (page - 1) * limit
    end = start + limit
    page_data = CUSTOMERS[start:end]

    return jsonify({
        "data": page_data,
        "total": len(CUSTOMERS),
        "page": page,
        "limit": limit,
    })


@app.route("/api/customers/<customer_id>")
def get_customer(customer_id):
    customer = CUSTOMERS_BY_ID.get(customer_id)
    if not customer:
        return jsonify({"error": "Customer not found"}), 404
    return jsonify({"data": customer})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
