"""
Chapter 7 Project: the serverless functions
-------------------------------------------
Each function handles one event, like an AWS Lambda handler. They keep nothing
in memory between calls (stateless): everything is stored in the database.
"""
import time
import uuid

import database

MENU = {"Burger": 5.5, "Pizza": 9.0, "Biryani": 4.0, "Juice": 2.0}


def place_order(event, context):
    """Triggered by an HTTP request. Checks, prices and saves the order."""
    customer = event.get("customer")
    items = event.get("items")
    if not isinstance(customer, str) or not customer.strip():
        raise ValueError("customer name is missing")
    if not isinstance(items, list) or not items:
        raise ValueError("the order has no items")
    unknown = [str(i) for i in items if not isinstance(i, str) or i not in MENU]
    if unknown:
        raise ValueError(f"not on the menu: {', '.join(unknown)}")

    time.sleep(0.05)                      # stands in for a payment service
    order = {"id": uuid.uuid4().hex[:8], "customer": customer.strip(),
             "items": items, "total": sum(MENU[i] for i in items)}
    database.save_order(order)
    context["publish"]("order.created", order)   # triggers the next function
    return order


def notify_restaurant(event, context):
    """Triggered by the order.created event, not by a user."""
    time.sleep(0.03)                      # stands in for an SMS service
    database.set_status(event["id"], "sent to restaurant")
