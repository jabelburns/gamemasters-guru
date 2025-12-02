from app.config import settings

class MerchGateway:
    def __init__(self):
        self.provider = "printful" if settings.PRINTFUL_API_KEY else "mock"

    def quote(self, creature):
        # Return mock quote for hat/mug/shirt
        return {
            "provider": self.provider,
            "items": [
                {"sku": "hat-basic", "name": "Embroidered Hat", "price": 22.0},
                {"sku": "mug-11oz", "name": "Ceramic Mug 11oz", "price": 12.0},
                {"sku": "tee-soft", "name": "Soft Tee", "price": 20.0},
            ],
            "currency": "USD"
        }

    def order(self, creature):
        # Normally: upload art, place order via provider API, return order id
        return {"status": "submitted", "order_id": f"mock_{creature.id}"}
