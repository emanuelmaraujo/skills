from queue_client import consume, publish

@consume("orders", retries=3, dead_letter="orders-dead")
def billing(message):
    charge(message["order_id"])
    publish("paid", message)

@consume("paid", retries=3, dead_letter="orders-dead")
def shipping(message):
    create_label(message["order_id"])
