# LOGISTIQ AI V4

Interactive logistics and supply-chain management + training simulator.

## Features
- Company-style customer, order, inventory, procurement, purchase order, delivery and fleet registers
- Add customers and orders; update order statuses; receive/issue stock
- Excel (.xlsx) and CSV imports with required-column and duplicate checks
- Excel exports for individual registers and a consolidated management workbook
- Training academy with operational cases
- Fictional Moroccan demo data

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Shared database (PC + phone)
The app can use Supabase Postgres via its REST API. Without Supabase secrets, it runs in demo/session mode and edits are not durable across restarts/devices.

1. Create a Supabase project.
2. Open SQL Editor and run `supabase_setup.sql`.
3. In Streamlit Community Cloud, open your app > Settings > Secrets.
4. Add:
```toml
[supabase]
url = "https://YOUR_PROJECT_REF.supabase.co"
key = "YOUR_SUPABASE_ANON_KEY"
```
Use the project URL and anon/public key from Supabase Project Settings > API. Do not put secrets in GitHub or share them in chat.
5. Reboot the Streamlit app.

## Import format
Use the in-app Excel templates. Keep required column headers unchanged. IDs must be unique. Choose Append for new IDs or Replace to replace a whole register.

## Important
All seeded records are fictional. This is a learning simulator, not a production ERP. No real emails, supplier orders, payments, GPS or carrier dispatch are sent. Review data and permissions before loading real company information.
