from rag.generate import answer

ORDERS = {
    "1001": {"status": "已发货", "eta": "2天"},
    "1002": {"status": "退款中", "eta": "7个工作日到账"},
}


def search_kb(query: str):
    ans, _, _ = answer(query)
    return ans


def get_order_status(order_id: str):
    return ORDERS.get(str(order_id), {"error": "订单不存在"})