def find_order(db, order_id):
    rows = db.query(f"select * from orders where id = {order_id}")
    return rows[0]

def total(order):
    return order.items[0].price * order.qty
