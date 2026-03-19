import os

import dlt
import httpx

from database import DATABASE_URL

MOCK_SERVER_URL = os.environ.get("MOCK_SERVER_URL", "http://mock-server:5000")


def fetch_all_customers() -> list[dict]:
    """Fetch all customers from the mock server, handling pagination."""
    all_customers = []
    page = 1
    limit = 50

    with httpx.Client(timeout=30.0) as client:
        while True:
            resp = client.get(
                f"{MOCK_SERVER_URL}/api/customers",
                params={"page": page, "limit": limit},
            )
            resp.raise_for_status()
            body = resp.json()

            data = body["data"]
            if not data:
                break

            all_customers.extend(data)

            if len(all_customers) >= body["total"]:
                break

            page += 1

    return all_customers


def run_ingestion() -> int:
    """Fetch customers from mock server and load into PostgreSQL using dlt.

    Returns the number of records processed.
    """
    raw_customers = fetch_all_customers()

    if not raw_customers:
        return 0

    pipeline = dlt.pipeline(
        pipeline_name="customer_pipeline",
        destination=dlt.destinations.postgres(DATABASE_URL),
        dataset_name="public",
    )

    pipeline.run(
        raw_customers,
        table_name="customers",
        write_disposition="merge",
        primary_key="customer_id",
        columns={
            "date_of_birth": {"data_type": "date"},
            "created_at": {"data_type": "timestamp"},
            "account_balance": {"data_type": "decimal"},
        },
    )

    return len(raw_customers)
