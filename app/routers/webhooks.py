from fastapi import APIRouter, Request

router = APIRouter(prefix="/webhooks", tags=["webhooks"])

@router.post("/stripe")
async def stripe_webhook(request: Request):
    payload = await request.body()
    # TODO: Verify signature using STRIPE_WEBHOOK_SECRET
    return {"ok": True}

@router.post("/printful")
async def printful_webhook(request: Request):
    data = await request.json()
    # Process order status updates
    return {"ok": True}
