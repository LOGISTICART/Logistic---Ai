# LOGISTIQ AI v2

Mobile-friendly Streamlit prototype for logistics and supply-chain operations.

## Included
- Simulation mode with fictional Moroccan company data.
- Real business data mode with CSV uploads.
- Operations dashboard, order status, inventory monitoring and priority alerts.
- Natural-language AI chat using the OpenAI API (optional; requires your own API key).
- Downloadable management report (Markdown) and orders CSV.

## Run
Install Python 3.10+ and run:
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Use on Android
The app runs in a browser. To use it on Android from anywhere, deploy it to a Streamlit-compatible host and open the app URL in Chrome. Deployment requires you to approve/sign in to a hosting account. Do not send your API key to anyone; enter it into the app's password field after deployment.

## CSV formats
Orders columns:
`order_id, customer, origin, destination, units, status, due_date, transport_cost_mad`

Inventory columns:
`sku, item, warehouse, stock_on_hand, reorder_level, unit_cost_mad`

Suppliers optional columns:
`supplier_id, supplier, category, on_time_pct, lead_time_days`

## Important limitations
This is a prototype, not production software. It does not connect to GPS, carriers, ERP/WMS/TMS systems, email or procurement platforms. It does not place purchase orders, dispatch vehicles, make payments or modify external systems. Add integrations only with explicit authorization, secure secret storage, audit logs, testing and human approval gates.
