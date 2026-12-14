# LOGISTIQ AI

Logistics and supply-chain management with an AI agent and a training simulator.

## Features
- Dashboard: late orders, low stock, transport spend
- Customers, products, warehouses, suppliers, orders, purchase orders, deliveries, vehicles
- Excel import and export
- AI agent (needs an Anthropic API key)
- Training: reorder point, EOQ, on-time rate

## Setup
1. Run `supabase_setup.sql` in Supabase.
2. In Streamlit Secrets set `APP_PASSWORD`, `SUPABASE_URL`, `SUPABASE_KEY`, `ANTHROPIC_API_KEY`.

Never commit keys or real company data.
