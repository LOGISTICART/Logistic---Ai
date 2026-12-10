import streamlit as st
import pandas as pd
import numpy as np
from datetime import date, timedelta

st.set_page_config(page_title="LOGISTIQ AI V3", page_icon="🚚", layout="wide")

st.markdown("""
<style>
.block-container{padding-top:1rem;padding-bottom:2rem}
[data-testid="stMetric"]{background:#fff;padding:12px;border:1px solid #e7edf4;border-radius:12px}
</style>
""", unsafe_allow_html=True)

TODAY = date.today()
st.title("🚚 LOGISTIQ AI")
st.caption("V3 · Moroccan logistics & supply-chain training simulator")

@st.cache_data
def demo_data():
    warehouses = pd.DataFrame([
        ["WH-TNG","Tangier Main Warehouse","Tangier",1800],
        ["WH-CAS","Casablanca Distribution Centre","Casablanca",2400],
        ["WH-RBT","Rabat Regional Store","Rabat",1100],
        ["WH-MRK","Marrakech Hub","Marrakech",1300]],
        columns=["warehouse_id","warehouse","city","capacity_units"])
    products = pd.DataFrame([
        ["SKU-001","Packaging boxes","Packaging","SUP-01",5.5,180,70,420,"WH-TNG"],
        ["SKU-002","Plastic components","Components","SUP-02",12,120,90,95,"WH-CAS"],
        ["SKU-003","Printed labels","Packaging","SUP-01",1.2,250,120,900,"WH-RBT"],
        ["SKU-004","Wooden pallets","Handling","SUP-03",110,80,35,62,"WH-TNG"],
        ["SKU-005","Protective wrap","Packaging","SUP-01",28,100,65,260,"WH-CAS"],
        ["SKU-006","Metal fittings","Components","SUP-04",8.5,80,60,205,"WH-MRK"],
        ["SKU-007","Safety cartons","Packaging","SUP-05",7,140,100,600,"WH-TNG"]],
        columns=["sku","product","category","supplier_id","unit_cost_mad","reorder_point","safety_stock","on_hand","warehouse_id"])
    suppliers = pd.DataFrame([
        ["SUP-01","Maghreb Packaging","Tangier",92,4],
        ["SUP-02","North Components","Casablanca",78,8],
        ["SUP-03","Atlas Pallets","Kenitra",96,3],
        ["SUP-04","Fes Industrial Parts","Fes",85,6],
        ["SUP-05","Rif Carton Solutions","Tetouan",89,5]],
        columns=["supplier_id","supplier","city","on_time_pct","lead_time_days"])
    customers = pd.DataFrame([
        ["CUS-01","Atlas Retail","Casablanca"],["CUS-02","North Market","Rabat"],
        ["CUS-03","Sahara Stores","Marrakech"],["CUS-04","Medina Supplies","Tangier"],
        ["CUS-05","Coastal Goods","Agadir"],["CUS-06","Fes Wholesale","Fes"]],
        columns=["customer_id","customer","city"])
    orders = pd.DataFrame([
        ["ORD-3001","CUS-01","SKU-001","WH-TNG",120,TODAY-timedelta(days=1),TODAY+timedelta(days=1),"In transit","TRK-01",1850],
        ["ORD-3002","CUS-02","SKU-002","WH-CAS",75,TODAY,TODAY+timedelta(days=2),"Preparing","TRK-02",920],
        ["ORD-3003","CUS-03","SKU-005","WH-CAS",210,TODAY-timedelta(days=4),TODAY-timedelta(days=1),"Delayed","TRK-03",2600],
        ["ORD-3004","CUS-04","SKU-003","WH-TNG",45,TODAY-timedelta(days=2),TODAY,"Delivered","TRK-01",650],
        ["ORD-3005","CUS-05","SKU-004","WH-RBT",160,TODAY,TODAY+timedelta(days=3),"In transit","TRK-04",2100],
        ["ORD-3006","CUS-06","SKU-006","WH-MRK",90,TODAY-timedelta(days=1),TODAY+timedelta(days=2),"Preparing","TRK-05",1100],
        ["ORD-3007","CUS-01","SKU-007","WH-TNG",130,TODAY-timedelta(days=2),TODAY+timedelta(days=1),"Delivered","TRK-02",980],
        ["ORD-3008","CUS-03","SKU-002","WH-CAS",95,TODAY-timedelta(days=3),TODAY-timedelta(days=1),"Delayed","TRK-03",1450],
        ["ORD-3009","CUS-05","SKU-005","WH-RBT",70,TODAY,TODAY+timedelta(days=4),"Preparing","TRK-04",1250]],
        columns=["order_id","customer_id","sku","warehouse_id","units","order_date","due_date","status","vehicle_id","transport_cost_mad"])
    fleet = pd.DataFrame([
        ["TRK-01","Truck 01","Available",1200,"Tangier"],
        ["TRK-02","Truck 02","On delivery",900,"Casablanca"],
        ["TRK-03","Truck 03","Maintenance",1500,"Casablanca"],
        ["TRK-04","Truck 04","On delivery",1800,"Rabat"],
        ["TRK-05","Truck 05","Available",1000,"Marrakech"]],
        columns=["vehicle_id","vehicle","status","capacity_kg","current_city"])
    pos = pd.DataFrame([
        ["PO-7001","SUP-02","SKU-002","WH-CAS",250,TODAY-timedelta(days=3),TODAY+timedelta(days=5),"Confirmed"],
        ["PO-7002","SUP-03","SKU-004","WH-TNG",60,TODAY-timedelta(days=1),TODAY+timedelta(days=2),"In transit"],
        ["PO-7003","SUP-01","SKU-001","WH-TNG",300,TODAY,TODAY+timedelta(days=4),"Draft"],
        ["PO-7004","SUP-04","SKU-006","WH-MRK",100,TODAY-timedelta(days=6),TODAY-timedelta(days=1),"Late"]],
        columns=["po_id","supplier_id","sku","warehouse_id","quantity","order_date","expected_date","status"])
    return warehouses, products, suppliers, customers, orders, fleet, pos

warehouses, products, suppliers, customers, orders, fleet, purchase_orders = demo_data()

with st.sidebar:
    st.header("Control centre")
    mode = st.radio("Workspace", ["Training simulation", "Import CSV data"])
    st.divider()
    st.subheader("AI analyst")
    api_key = st.text_input("OpenAI API key (optional)", type="password")
    model = st.selectbox("AI model", ["gpt-4.1-mini", "gpt-4.1"])
    st.caption("Never commit API keys to GitHub. AI chat is optional.")
    st.divider()
    st.caption("Training only: no real purchasing, dispatching, payments or system updates.")

if mode == "Import CSV data":
    st.subheader("Import practice datasets")
    st.info("Upload Orders and Inventory CSV files. Optional files enrich the analysis.")
    c1,c2,c3,c4 = st.columns(4)
    f_orders = c1.file_uploader("Orders CSV", type="csv")
    f_products = c2.file_uploader("Inventory CSV", type="csv")
    f_suppliers = c3.file_uploader("Suppliers CSV", type="csv")
    f_warehouses = c4.file_uploader("Warehouses CSV", type="csv")
    if f_orders and f_products:
        try:
            orders, products = pd.read_csv(f_orders), pd.read_csv(f_products)
            if f_suppliers: suppliers = pd.read_csv(f_suppliers)
            if f_warehouses: warehouses = pd.read_csv(f_warehouses)
        except Exception as e:
            st.error(f"CSV import error: {e}")
            st.stop()
    else:
        st.warning("Upload the two required files to switch from demo data.")

required_o = {"order_id","units","status","due_date","transport_cost_mad"}
required_p = {"sku","product","on_hand","reorder_point","unit_cost_mad"}
mo, mp = required_o-set(orders.columns), required_p-set(products.columns)
if mo or mp:
    st.error(f"Missing columns — Orders: {sorted(mo)} | Inventory: {sorted(mp)}")
    st.stop()

orders, products = orders.copy(), products.copy()
for col in ["units","transport_cost_mad"]:
    orders[col] = pd.to_numeric(orders[col], errors="coerce").fillna(0)
for col in ["on_hand","reorder_point","unit_cost_mad"]:
    products[col] = pd.to_numeric(products[col], errors="coerce").fillna(0)
orders["due_date"] = pd.to_datetime(orders["due_date"], errors="coerce").dt.date
low_stock = products[products.on_hand < products.reorder_point].copy()
delayed = orders[orders.status.astype(str).str.lower().str.contains("delay|late",na=False)]
delivered = orders[orders.status.astype(str).str.lower().eq("delivered")]
spend = orders.transport_cost_mad.sum()
units = orders.units.sum()
delivery_share = len(delivered)/len(orders)*100 if len(orders) else 0

def csv_bytes(df):
    return df.to_csv(index=False).encode("utf-8")

tabs = st.tabs(["📊 Dashboard","🧾 Orders","📦 Inventory & warehouses","🛒 Procurement","🚛 Transport & fleet","🎓 Training academy","🧠 AI analyst","📑 Reports"])

with tabs[0]:
    st.subheader("Executive operations overview")
    a,b,c,d = st.columns(4)
    a.metric("Customer orders",len(orders))
    b.metric("Units requested",f"{units:,.0f}")
    c.metric("Low-stock SKUs",len(low_stock))
    d.metric("Transport spend",f"{spend:,.0f} MAD")
    a,b,c = st.columns(3)
    a.metric("Delivered order share",f"{delivery_share:.1f}%")
    b.metric("Delayed orders",len(delayed))
    c.metric("Open orders",len(orders)-len(delivered))
    left,right = st.columns(2)
    left.markdown("#### Order status")
    left.bar_chart(orders.status.value_counts())
    right.markdown("#### Stock by SKU")
    right.bar_chart(products.set_index("sku").on_hand)
    st.markdown("#### Priority alerts")
    if len(delayed): st.error(f"{len(delayed)} delayed orders need investigation.")
    if len(low_stock): st.warning(f"{len(low_stock)} SKUs are below reorder point. Check open POs before replenishing.")
    if not len(delayed) and not len(low_stock): st.success("No critical alerts detected.")
    st.caption("Delivered share is not OTIF. Actual delivery timestamps and delivered quantities are not included.")

with tabs[1]:
    st.subheader("Customer order register")
    statuses = sorted(orders.status.dropna().astype(str).unique())
    chosen = st.multiselect("Status filter",statuses,default=statuses)
    view = orders[orders.status.astype(str).isin(chosen)]
    st.dataframe(view,use_container_width=True,hide_index=True)
    st.download_button("Download orders CSV",csv_bytes(view),"logistiq_orders.csv","text/csv")
    st.markdown("#### Units by status")
    st.bar_chart(view.groupby("status").units.sum())

with tabs[2]:
    st.subheader("Inventory health")
    inv = products.copy()
    inv["gap_to_reorder"] = (inv.reorder_point-inv.on_hand).clip(lower=0)
    inv["stock_status"] = np.where(inv.on_hand<inv.reorder_point,"REORDER","OK")
    st.dataframe(inv,use_container_width=True,hide_index=True)
    st.markdown("#### Replenishment alerts")
    if len(low_stock): st.dataframe(low_stock,use_container_width=True,hide_index=True)
    else: st.success("All SKUs are at or above reorder point.")
    st.markdown("#### Warehouse register")
    st.dataframe(warehouses,use_container_width=True,hide_index=True)
    st.caption("Warehouse utilisation is not calculated because item volume data is not modelled.")

with tabs[3]:
    st.subheader("Procurement & supplier scorecard")
    if {"supplier","on_time_pct","lead_time_days"}.issubset(suppliers.columns):
        score = suppliers.copy()
        score["performance_band"] = np.where(score.on_time_pct>=95,"Strong",np.where(score.on_time_pct>=85,"Monitor","Improvement required"))
        st.dataframe(score,use_container_width=True,hide_index=True)
    else: st.info("Supplier scorecard needs supplier, on_time_pct and lead_time_days columns.")
    st.markdown("#### Purchase orders (simulated)")
    st.dataframe(purchase_orders,use_container_width=True,hide_index=True)
    st.download_button("Download purchase orders CSV",csv_bytes(purchase_orders),"logistiq_purchase_orders.csv","text/csv")
    st.caption("No purchase orders are sent to suppliers.")

with tabs[4]:
    st.subheader("Transport & fleet control")
    st.dataframe(fleet,use_container_width=True,hide_index=True)
    if "vehicle_id" in orders.columns:
        st.markdown("#### Transport spend by vehicle")
        st.bar_chart(orders.groupby("vehicle_id").transport_cost_mad.sum())
    st.metric("Average transport cost per order",f"{spend/len(orders):,.2f} MAD" if len(orders) else "0 MAD")
    st.caption("Fleet locations and statuses are fictional. No GPS or carrier connection is active.")

with tabs[5]:
    st.subheader("Logistics manager training academy")
    cases = {
      "Inventory shortage":("SKU-002 has 95 units available, reorder point 120, and supplier lead time 8 days. A new order requests 95 units.","What should you check before deciding the replenishment quantity?",["open purchase orders","demand during lead time","safety stock","supplier reliability","required quantity"]),
      "Delivery delay":("A delayed order is needed by a customer for a promotion. Transport cost is already high.","Give your first three actions as logistics coordinator.",["confirm shipment status","customer impact","revised ETA","root cause","recovery cost"]),
      "Supplier selection":("Supplier A is cheaper but has 78% on-time delivery and 8-day lead time. Supplier B has 96% on-time delivery and 3-day lead time but costs more.","Which supplier would you choose for a critical item? What else do you need to know?",["total cost","quality","capacity","lead time variability","criticality","stock coverage"]),
      "Transport cost review":("Two routes have similar delivery volumes, but one has a much higher cost per order.","What data do you need before changing the route or carrier?",["distance","load factor","vehicle type","fuel","tolls","service level"])
    }
    case = st.selectbox("Choose a case",list(cases))
    st.info(cases[case][0])
    st.write("**Your assignment:**",cases[case][1])
    answer = st.text_area("Write your management decision",height=150)
    if st.button("Check my reasoning"):
        if len(answer.strip())<25: st.warning("Add more detail so your reasoning can be reviewed.")
        else:
            found=[k for k in cases[case][2] if k.lower() in answer.lower()]
            missing=[k for k in cases[case][2] if k.lower() not in answer.lower()]
            st.success(f"You covered {len(found)} of {len(cases[case][2])} suggested concepts.")
            if found: st.write("Identified:",", ".join(found))
            if missing: st.info("Consider also:",", ".join(missing))
            st.caption("This is a learning aid based on keywords, not a formal assessment.")

with tabs[6]:
    st.subheader("Ask LOGISTIQ AI")
    st.write("Ask for KPI explanations, operational priorities, calculations or feedback on your training decisions.")
    if "history" not in st.session_state: st.session_state.history=[]
    for m in st.session_state.history:
        with st.chat_message(m["role"]): st.markdown(m["content"])
    prompt=st.chat_input("Example: What should I prioritize today and why?")
    if prompt:
        st.session_state.history.append({"role":"user","content":prompt})
        with st.chat_message("user"): st.markdown(prompt)
        context=f"Orders:\n{orders.head(40).to_string(index=False)}\nInventory:\n{products.to_string(index=False)}\nSuppliers:\n{suppliers.to_string(index=False)}\nPurchase orders:\n{purchase_orders.to_string(index=False)}"
        if not api_key:
            reply=f"AI chat is not connected because no API key was provided. Built-in alerts: {len(delayed)} delayed orders and {len(low_stock)} low-stock SKUs. You can still use the dashboards and training cases."
        else:
            try:
                from openai import OpenAI
                client=OpenAI(api_key=api_key)
                result=client.responses.create(model=model,instructions="You are LOGISTIQ AI, a patient logistics manager and trainer. Use only supplied data for company-specific claims. Explain calculations and assumptions. Separate facts from recommendations. Teach the user how to reason. Never claim to execute actions.",input=f"DATA:\n{context}\n\nQUESTION:\n{prompt}")
                reply=result.output_text
            except Exception as e: reply=f"AI connection failed. Check the API key and API access. Details: {e}"
        st.session_state.history.append({"role":"assistant","content":reply})
        with st.chat_message("assistant"): st.markdown(reply)

with tabs[7]:
    st.subheader("Management reports")
    report_type=st.selectbox("Report type",["Daily operations","Inventory & replenishment","Procurement","Transport cost","Full management"])
    report=f"""# LOGISTIQ AI — {report_type}
Generated: {TODAY.isoformat()}
Workspace: {mode}

## Executive KPIs
- Orders: {len(orders)}
- Units requested: {units:,.0f}
- Delivered order share: {delivery_share:.1f}%
- Delayed orders: {len(delayed)}
- Low-stock SKUs: {len(low_stock)}
- Transport spend: {spend:,.2f} MAD

## Delayed orders
{delayed.to_string(index=False) if len(delayed) else "None"}

## Inventory below reorder point
{low_stock.to_string(index=False) if len(low_stock) else "None"}

## Supplier register
{suppliers.to_string(index=False)}

## Purchase orders
{purchase_orders.to_string(index=False)}

## Recommendations
1. Investigate delayed orders and confirm revised delivery commitments.
2. Check open purchase orders and lead-time demand before replenishment.
3. Compare supplier total cost, quality and reliability.
4. Compare transport cost with distance, load factor and service requirements.

## Limitations
This is a fictional training dataset or uploaded CSV snapshot. It is not a live ERP/WMS/TMS, GPS, carrier or audited financial report. OTIF is not calculated without actual delivery timestamps and delivered quantities.
"""
    st.text_area("Report preview",report,height=400)
    st.download_button("Download management report",report,f"logistiq_report_{TODAY.isoformat()}.md","text/markdown")
    st.download_button("Download inventory CSV",csv_bytes(products),"logistiq_inventory.csv","text/csv")

st.divider()
st.caption("LOGISTIQ AI V3 · Educational simulator · Verify recommendations. No autonomous purchasing, dispatching, payments or external-system changes.")
