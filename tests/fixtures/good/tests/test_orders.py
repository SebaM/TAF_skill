def test_order_is_confirmed(orders):
    message = orders.place_order(product="book", quantity=2)
    assert "Confirmed" in message
