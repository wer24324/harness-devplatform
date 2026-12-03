def legacy_query_order_status(order_id: str) -> dict:
    """模拟老系统中的同步查询函数（零修改直接复用）"""
    if not order_id.startswith("ORD-"):
        raise ValueError("订单号必须以 ORD- 开头")
    return {"order_id": order_id, "status": "SHIPPED", "carrier": "SF-Express"}
