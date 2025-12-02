# SnapBeast Backend

**What it does**
- Upload a photo
- Generate a creature (monster/companion/familiar) with an alignment slider (0 evil ↔ 1 wholesome)
- Auto‑make portrait, circular VTT token, and PDF stat block
- Get instant merch quotes and place mock orders

## Run Locally (Replit‑friendly)
1. Create a new **Python** Replit and upload this folder (or unzip it into the workspace).
2. Open the Replit shell and run:
   ```bash
   pip install -r requirements.txt
   bash run.sh
   ```
3. Open the webview to see the API root. Swagger is at `/docs`.

## Example Flow (cURL)
```bash
# 1) Anon user (optional; you can skip and just upload)
curl -sX POST http://localhost:8000/auth/anon

# 2) Upload an image
curl -s -F "file=@./dog.png" http://localhost:8000/uploads/

# 3) Start generation
curl -s -X POST http://localhost:8000/generate/   -H 'Content-Type: application/json'   -d '{"upload_id": "<upload_id>", "mode": "companion", "alignment": 0.8}'

# 4) Poll job
curl -s http://localhost:8000/generate/<job_id>

# 5) Get creature JSON
curl -s http://localhost:8000/creatures/<creature_id>

# 6) Download exports
curl -O http://localhost:8000/exports/<creature_id>/pdf
curl -O http://localhost:8000/exports/<creature_id>/token
```

## Notes
- Replace the AI stubs in `app/services/ai.py` with your LLM/VLM calls for real analysis, image gen, and lore writing.
- Swap `Storage` to S3 or Supabase Storage in prod.
- Replace auth with OAuth or Supabase.
- Merch gateway is pluggable; wire to Printful/Printify and Stripe checkout + webhooks.
