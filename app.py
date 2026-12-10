import streamlit as st
import pandas as pd
from datetime import date, timedelta
from io import BytesIO
import json
import os

st.set_page_config(page_title="LOGISTIQ AI", page_icon="🚚", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.2rem; padding-bottom: 2rem;}
[data-testid="stMetric"] {background:#fff; padding:14px; border-radius:12px; border:1px solid #e7edf4;}
.stChatMessage {border-radius:12px;}
</style>
""", unsafe_allow_html=True)

st.title("🚚 LOGISTIQ AI")
st.caption("Your intelligent logistics, supply chain & operations analyst")

with st.sidebar:
    st.header("Control Center")
    mode = st.radio("Data mode", ["Simulation", "Real business data"])
    st.divider()
    st.subheader("AI connection")
    api_key = st.text_input("OpenAI API key", type="password", help="Optional for dashboard analysis. Required for natural-language AI chat. It is used only for this app session.")
    model = st.selectbox("AI model", ["gpt-4.1-mini", "gpt-4.1"], index=0)
    st.caption("Your API key is not saved by this prototype.")
    st.divider()
    st.caption("Prototype: decision support only. It does not dispatch vehicles, place orders or change business systems.")

def sample_data():
    today = date.today()
    orders = pd.DataFrame([
        ["ORD-1001","Atlas Retail","Tangier","Casablanca",120,"In transit",today+timedelta(days=1),1850],
        ["ORD-1002","North Market","Tangier","Rabat",75,"Preparing",today+timedelta(days=2),920],
        ["ORD-1003","Sahara Stores","Casablanca","Marrakech",210,"Delayed",today-timedelta(days=1),2600],
        ["ORD-1004","Medina Supplies","Kenitra","Tangier",45,"Delivered",today,650],
        ["ORD-1005","Coastal Goods","Rabat","Agadir",160,"In transit",today+timedelta(days=3),2100],
        ["ORD-1006","Atlas Retail","Fes","Tangier",90,"Preparing",today+timedelta(days=2),1100],
    ], columns=["order_id","customer","origin","destination","units","status","due_date","transport_cost_mad"])
    inventory = pd.DataFrame([
        ["SKU-01","Packaging boxes","Tangier",420,150,35],
        ["SKU-02","Plastic components","Casablanca",95,120,28],
        ["SKU-03","Labels","Rabat",800,200,8],
        ["SKU-04","Pallets","Tangier",62,80,110],
        ["SKU-05","Protective wrap","Casablanca",260,100,42],
    ], columns=["sku","item","warehouse","stock_on_hand","reorder_level","unit_cost_mad"])
    suppliers = pd.DataFrame([
        ["SUP-01","Maghreb Packaging","Packaging",92,3],
        ["SUP-02","North Components","Components",78,7],
        ["SUP-03","Atlas Materials","Pallets",96,2],
    ], columns=["supplier_id","supplier","category","on_time_pct","lead_time_days"])
    return orders, inventory, suppliers

def read_real_data():
    st.subheader("Import business data")
    st.write("Upload CSV exports. Required column names are listed below.")
    a,b,c = st.columns(3)
    of = a.file_uploader("Orders CSV", type="csv")
    inf = b.file_uploader("Inventory CSV", type="csv")
    sf = c.file_uploader("Suppliers CSV (optional)", type="csv")
    st.caption("Orders: order_id, customer, origin, destination, units, status, due_date, transport_cost_mad")
    st.caption("Inventory: sku, item, warehouse, stock_on_hand, reorder_level, unit_cost_mad")
    st.caption("Suppliers: supplier_id, supplier, category, on_time_pct, lead_time_days")
    if not of or not inf:
        st.info("Upload Orders and Inventory CSV files to continue.")
        st.stop()
    return pd.read_csv(of), pd.read_csv(inf), pd.read_csv(sf) if sf else pd.DataFrame(columns=["supplier_id","supplier","category","on_time_pct","lead_time_days"])

if mode == "Simulation":
    orders, inventory, suppliers = sample_data()
    st.info("Simulation mode: fictional Moroccan logistics data. No real operations are affected.")
else:
    orders, inventory, suppliers = read_real_data()

required_orders = {"order_id","customer","origin","destination","units","status","due_date","transport_cost_mad"}
required_inventory = {"sku","item","warehouse","stock_on_hand","reorder_level","unit_cost_mad"}
missing_o = required_orders - set(orders.columns)
missing_i = required_inventory - set(inventory.columns)
if missing_o or missing_i:
    st.error(f"Missing columns — Orders: {sorted(missing_o)} | Inventory: {sorted(missing_i)}")
    st.stop()

orders = orders.copy()
inventory = inventory.copy()
for col in ["units","transport_cost_mad"]:
    orders[col] = pd.to_numeric(orders[col], errors="coerce").fillna(0)
for col in ["stock_on_hand","reorder_level","unit_cost_mad"]:
    inventory[col] = pd.to_numeric(inventory[col], errors="coerce").fillna(0)
orders["due_date"] = pd.to_datetime(orders["due_date"], errors="coerce").dt.date

low_stock = inventory[inventory["stock_on_hand"] < inventory["reorder_level"]].copy()
delayed = orders[orders["status"].astype(str).str.lower().str.contains("delay", na=False)].copy()
total_spend = orders["transport_cost_mad"].sum()
total_units = orders["units"].sum()
delivered_count = int(orders["status"].astype(str).str.lower().eq("delivered").sum())
delivery_rate = (delivered_count / len(orders) * 100) if len(orders) else 0

def build_analysis():
    lines = [
        f"Orders: {len(orders)}",
        f"Units in orders: {total_units:.0f}",
        f"Transport spend: {total_spend:,.2f} MAD",
        f"Orders marked delivered: {delivered_count} ({delivery_rate:.1f}%)",
        f"Orders marked delayed: {len(delayed)}",
        f"Inventory SKUs below reorder level: {len(low_stock)}",
    ]
    if len(low_stock):
        for _, r in low_stock.iterrows():
            lines.append(f"LOW STOCK: {r['item']} at {r['warehouse']}: stock {r['stock_on_hand']:.0f}, reorder level {r['reorder_level']:.0f}, gap {r['reorder_level']-r['stock_on_hand']:.0f}.")
    if len(delayed):
        for _, r in delayed.iterrows():
            lines.append(f"DELAYED ORDER: {r['order_id']} for {r['customer']}, {r['origin']} to {r['destination']}, due {r['due_date']}.")
    if len(suppliers) and {"supplier","on_time_pct","lead_time_days"}.issubset(suppliers.columns):
        lines.append("Supplier performance:")
        for _, r in suppliers.iterrows():
            lines.append(f"{r['supplier']}: on-time {r['on_time_pct']}%, lead time {r['lead_time_days']} days.")
    return "\n".join(lines)

analysis_text = build_analysis()

tab1, tab2, tab3, tab4 = st.tabs(["📊 Dashboard", "🧠 Ask LOGISTIQ", "📑 Reports", "📁 Data"])

with tab1:
    st.subheader("Operations overview")
    x1,x2,x3,x4 = st.columns(4)
    x1.metric("Total orders", f"{len(orders):,}")
    x2.metric("Units ordered", f"{total_units:,.0f}")
    x3.metric("Low-stock SKUs", f"{len(low_stock)}")
    x4.metric("Transport spend", f"{total_spend:,.0f} MAD")
    a,b = st.columns([1.2,1])
    with a:
        st.markdown("#### Order register")
        st.dataframe(orders, use_container_width=True, hide_index=True)
    with b:
        st.markdown("#### Order status")
        st.bar_chart(orders["status"].value_counts())
    st.markdown("#### Inventory health")
    inv_view = inventory.copy()
    inv_view["reorder_status"] = inv_view.apply(lambda r: "REORDER" if r["stock_on_hand"] < r["reorder_level"] else "OK", axis=1)
    st.dataframe(inv_view, use_container_width=True, hide_index=True)
    st.markdown("#### Priority alerts")
    if len(low_stock) == 0 and len(delayed) == 0:
        st.success("No low-stock or delayed-order alerts detected in the current dataset.")
    for _, r in low_stock.iterrows():
        st.warning(f"Stock risk: {r['item']} at {r['warehouse']} is {r['reorder_level']-r['stock_on_hand']:.0f} units below reorder level.")
    for _, r in delayed.iterrows():
        st.error(f"Delivery risk: {r['order_id']} for {r['customer']} is marked delayed.")

with tab2:
    st.subheader("Talk to your operations analyst")
    st.write("Ask about orders, stock, suppliers, delivery performance or costs. AI chat requires an API key.")
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    prompt = st.chat_input("Example: What should I prioritize today?")
    if prompt:
        st.session_state.chat_history.append({"role":"user","content":prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        if not api_key:
            answer = "I can show dashboard alerts and the built-in analysis without an API key. To enable conversational AI, add your OpenAI API key in the sidebar. Your current data summary is:\n\n" + analysis_text
        else:
            try:
                from openai import OpenAI
                client = OpenAI(api_key=api_key)
                response = client.responses.create(
                    model=model,
                    instructions=("You are LOGISTIQ AI, a careful logistics and supply-chain analyst. "
                                  "Answer using the supplied company data only. State assumptions and data gaps. "
                                  "Give practical recommendations, explain calculations, and never claim to have "
                                  "executed actions. Ask for approval before any consequential action."),
                    input=f"CURRENT BUSINESS DATA:\n{analysis_text}\n\nUSER QUESTION:\n{prompt}"
                )
                answer = response.output_text
            except Exception as e:
                answer = f"I couldn't reach the AI service. Check the API key, internet connection and API access. Technical detail: {e}"
        st.session_state.chat_history.append({"role":"assistant","content":answer})
        with st.chat_message("assistant"):
            st.markdown(answer)

with tab3:
    st.subheader("Management reports")
    report_type = st.selectbox("Report type", ["Daily operations summary", "Inventory & replenishment", "Delivery performance", "Transportation cost review", "Full management report"])
    generated = f"""# LOGISTIQ AI — {report_type}
Generated: {date.today().isoformat()}
Data mode: {mode}

## Executive overview
- Orders in dataset: {len(orders)}
- Units in orders: {total_units:,.0f}
- Transport spend: {total_spend:,.2f} MAD
- Delivered orders: {delivered_count}
- Delayed orders: {len(delayed)}
- SKUs below reorder level: {len(low_stock)}

## Operational findings
{analysis_text}

## Recommended actions
1. Investigate all delayed orders and confirm revised delivery estimates.
2. Review replenishment for every SKU below its reorder level.
3. Compare transport spend by route and shipment volume before changing carrier or route allocations.
4. Review supplier lead times and on-time performance where supplier data is available.

## Limitations
This report reflects only the data uploaded or included in the simulation. It is not an audited financial statement or a live carrier status report.
"""
    st.text_area("Report preview", generated, height=360)
    st.download_button("⬇️ Download report (Markdown)", generated, file_name=f"logistiq_{date.today().isoformat()}.md", mime="text/markdown")
    csv_bytes = orders.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download orders data (CSV)", csv_bytes, file_name="logistiq_orders.csv", mime="text/csv")

with tab4:
    st.subheader("Business data")
    st.markdown("#### Suppliers")
    st.dataframe(suppliers, use_container_width=True, hide_index=True)
    st.markdown("#### Inventory")
    st.dataframe(inventory, use_container_width=True, hide_index=True)
    st.markdown("#### Current analysis context")
    st.code(analysis_text)

st.divider()
st.caption("LOGISTIQ AI v2 • Prototype for testing. Verify all recommendations. No autonomous purchasing, dispatching, payments or external system changes.")
