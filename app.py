import streamlit as st
import pandas as pd
import numpy as np
import requests
import io, json
from datetime import date, datetime, timedelta

st.set_page_config(page_title="LOGISTIQ AI V4", page_icon="🚚", layout="wide")
st.markdown("""
<style>
.block-container{padding-top:1rem;padding-bottom:2rem}
[data-testid="stMetric"]{background:#18212b;padding:12px;border:1px solid #344253;border-radius:12px}
.stButton>button{border-radius:9px}
</style>
""", unsafe_allow_html=True)

TODAY = date.today()
TABLES = ["customers","products","warehouses","suppliers","orders","purchase_orders","deliveries","vehicles"]
DEMO = {
"customers": pd.DataFrame([
["CUS-001","Atlas Retail","Casablanca","0600000001","retail@example.test"],
["CUS-002","North Market","Rabat","0600000002","north@example.test"],
["CUS-003","Sahara Stores","Marrakech","0600000003","sahara@example.test"],
["CUS-004","Medina Supplies","Tangier","0600000004","medina@example.test"]],
columns=["customer_id","customer_name","city","phone","email"]),
"products": pd.DataFrame([
["SKU-001","Packaging boxes","Packaging","SUP-001",5.5,180,70,420,"WH-TNG"],
["SKU-002","Plastic components","Components","SUP-002",12,120,90,95,"WH-CAS"],
["SKU-003","Printed labels","Packaging","SUP-001",1.2,250,120,900,"WH-RBT"],
["SKU-004","Wooden pallets","Handling","SUP-003",110,80,35,62,"WH-TNG"],
["SKU-005","Protective wrap","Packaging","SUP-001",28,100,65,260,"WH-CAS"]],
columns=["sku","product_name","category","supplier_id","unit_cost_mad","reorder_point","safety_stock","on_hand","warehouse_id"]),
"warehouses": pd.DataFrame([
["WH-TNG","Tangier Main Warehouse","Tangier",1800],
["WH-CAS","Casablanca Distribution Centre","Casablanca",2400],
["WH-RBT","Rabat Regional Store","Rabat",1100],
["WH-MRK","Marrakech Hub","Marrakech",1300]],
columns=["warehouse_id","warehouse_name","city","capacity_units"]),
"suppliers": pd.DataFrame([
["SUP-001","Maghreb Packaging","Tangier",92,4],
["SUP-002","North Components","Casablanca",78,8],
["SUP-003","Atlas Pallets","Kenitra",96,3]],
columns=["supplier_id","supplier_name","city","on_time_pct","lead_time_days"]),
"orders": pd.DataFrame([
["ORD-4001","CUS-001","SKU-001","WH-TNG",120,str(TODAY-timedelta(days=1)),str(TODAY+timedelta(days=1)),"In transit",1850],
["ORD-4002","CUS-002","SKU-002","WH-CAS",75,str(TODAY),str(TODAY+timedelta(days=2)),"Preparing",920],
["ORD-4003","CUS-003","SKU-005","WH-CAS",210,str(TODAY-timedelta(days=4)),str(TODAY-timedelta(days=1)),"Delayed",2600]],
columns=["order_id","customer_id","sku","warehouse_id","units","order_date","due_date","status","transport_cost_mad"]),
"purchase_orders": pd.DataFrame([
["PO-8001","SUP-002","SKU-002","WH-CAS",250,str(TODAY-timedelta(days=3)),str(TODAY+timedelta(days=5)),"Confirmed"],
["PO-8002","SUP-003","SKU-004","WH-TNG",60,str(TODAY-timedelta(days=1)),str(TODAY+timedelta(days=2)),"In transit"]],
columns=["po_id","supplier_id","sku","warehouse_id","quantity","order_date","expected_date","status"]),
"deliveries": pd.DataFrame([
["DEL-9001","ORD-4001","TRK-001",str(TODAY+timedelta(days=1)),"Planned",None],
["DEL-9002","ORD-4002","TRK-002",str(TODAY+timedelta(days=2)),"Preparing",None]],
columns=["delivery_id","order_id","vehicle_id","planned_date","status","actual_date"]),
"vehicles": pd.DataFrame([
["TRK-001","Truck 01","Available",1200,"Tangier"],
["TRK-002","Truck 02","On delivery",900,"Casablanca"],
["TRK-003","Truck 03","Maintenance",1500,"Casablanca"]],
columns=["vehicle_id","vehicle_name","status","capacity_kg","current_city"])
}
REQUIRED = {
"customers":["customer_id","customer_name","city"],
"products":["sku","product_name","unit_cost_mad","reorder_point","safety_stock","on_hand","warehouse_id"],
"warehouses":["warehouse_id","warehouse_name","city","capacity_units"],
"suppliers":["supplier_id","supplier_name","city"],
"orders":["order_id","customer_id","sku","warehouse_id","units","order_date","due_date","status"],
"purchase_orders":["po_id","supplier_id","sku","warehouse_id","quantity","order_date","expected_date","status"],
"deliveries":["delivery_id","order_id","vehicle_id","planned_date","status"],
"vehicles":["vehicle_id","vehicle_name","status","capacity_kg","current_city"]
}
def db_config():
    try:
        return st.secrets.get("supabase", {})
    except Exception:
        return {}

def db_ready():
    c=db_config()
    return bool(c.get("url") and c.get("key"))

def db_headers():
    key=db_config().get("key","")
    return {"apikey":key,"Authorization":f"Bearer {key}","Content-Type":"application/json","Prefer":"return=representation"}

def db_load(table):
    c=db_config()
    r=requests.get(c["url"].rstrip("/")+"/rest/v1/"+table,headers=db_headers(),params={"select":"*"},timeout=20)
    r.raise_for_status()
    return pd.DataFrame(r.json())

def db_save(table, df):
    c=db_config()
    # Upsert on primary key; rows with blank identifiers are rejected.
    keys={"customers":"customer_id","products":"sku","warehouses":"warehouse_id","suppliers":"supplier_id","orders":"order_id","purchase_orders":"po_id","deliveries":"delivery_id","vehicles":"vehicle_id"}
    records=df.replace({np.nan:None}).to_dict("records")
    if not records: return
    r=requests.post(c["url"].rstrip("/")+"/rest/v1/"+table,headers={**db_headers(),"Prefer":"resolution=merge-duplicates,return=minimal"},params={"on_conflict":keys[table]},json=records,timeout=30)
    r.raise_for_status()

def init_data():
    if "data" not in st.session_state:
        if db_ready():
            try:
                st.session_state.data={t:db_load(t) for t in TABLES}
                st.session_state.db_error=None
            except Exception as e:
                st.session_state.data={t:d.copy() for t,d in DEMO.items()}
                st.session_state.db_error=str(e)
        else:
            st.session_state.data={t:d.copy() for t,d in DEMO.items()}
            st.session_state.db_error=None
    return st.session_state.data

data=init_data()
def persist(table):
    if db_ready():
        try:
            db_save(table,data[table])
            st.toast(f"{table.replace('_',' ').title()} saved to shared database.")
        except Exception as e:
            st.error(f"Database save failed: {e}")
    else:
        st.warning("Demo/session mode: changes are not permanently synchronized yet. Configure Supabase to enable shared saved records.")

def next_id(prefix, df, col):
    nums=[]
    for x in df[col].astype(str) if col in df else []:
        try: nums.append(int(x.split("-")[-1]))
        except: pass
    return f"{prefix}-{max(nums+[0])+1:04d}"

def xlsx_bytes(df, sheet="Data"):
    b=io.BytesIO()
    with pd.ExcelWriter(b,engine="openpyxl") as w: df.to_excel(w,index=False,sheet_name=sheet[:31])
    return b.getvalue()

def validate_import(table, df):
    missing=set(REQUIRED[table])-set(df.columns)
    if missing: return f"Missing required columns: {', '.join(sorted(missing))}"
    key=REQUIRED[table][0]
    if df[key].isna().any() or df[key].astype(str).str.strip().eq("").any(): return f"{key} contains blank values."
    if df[key].duplicated().any(): return f"Duplicate {key} values found."
    return None

st.title("🚚 LOGISTIQ AI")
st.caption("V4 · Interactive logistics management + professional training simulator")
with st.sidebar:
    st.header("Workspace")
    mode=st.radio("Choose your mode",["Company operations","Training simulator"])
    st.divider()
    if db_ready():
        st.success("Shared database configured")
    else:
        st.warning("Local demo/session mode")
        st.caption("To synchronize changes across phone and PC, configure Supabase using the included SQL setup guide.")
    if st.button("Reset demo data"):
        st.session_state.data={t:d.copy() for t,d in DEMO.items()}
        st.rerun()
    st.caption("All built-in company records are fictional training data.")

if st.session_state.get("db_error"):
    st.error("Could not load the shared database. Check Supabase URL, key, SQL setup and table permissions.")
    st.caption(str(st.session_state.db_error))

tabs=st.tabs(["📊 Dashboard","👥 Customers","🧾 Orders","📦 Inventory & warehouses","🛒 Procurement","🚚 Deliveries & fleet","📥 Excel import/export","🎓 Training academy","📑 Reports"])
customers=data["customers"]; products=data["products"]; orders=data["orders"]; pos=data["purchase_orders"]
with tabs[0]:
    st.subheader("Executive operations overview")
    delayed=orders[orders.status.astype(str).str.lower().eq("delayed")] if len(orders) else orders
    delivered=orders[orders.status.astype(str).str.lower().eq("delivered")] if len(orders) else orders
    low=products[pd.to_numeric(products.on_hand,errors="coerce").fillna(0)<pd.to_numeric(products.reorder_point,errors="coerce").fillna(0)] if len(products) else products
    a,b,c,d=st.columns(4)
    a.metric("Customers",len(customers)); b.metric("Orders",len(orders)); c.metric("Low-stock SKUs",len(low)); d.metric("Delayed orders",len(delayed))
    e,f,g=st.columns(3)
    e.metric("Units ordered",f"{pd.to_numeric(orders.get('units',pd.Series(dtype=float)),errors='coerce').fillna(0).sum():,.0f}")
    f.metric("Delivered orders",len(delivered))
    g.metric("Transport spend",f"{pd.to_numeric(orders.get('transport_cost_mad',pd.Series(dtype=float)),errors='coerce').fillna(0).sum():,.0f} MAD")
    if len(orders): st.bar_chart(orders.status.value_counts())
    if len(low): st.warning("Replenishment review required: "+", ".join(low.sku.astype(str).tolist()))
    if len(delayed): st.error(f"{len(delayed)} delayed orders need investigation.")
    st.info("Use the tabs to create records, update operations and import/export Excel workbooks.")

with tabs[1]:
    st.subheader("Customer master data")
    st.dataframe(customers,use_container_width=True,hide_index=True)
    with st.form("add_customer"):
        st.markdown("#### Add a customer")
        c1,c2=st.columns(2)
        name=c1.text_input("Customer / company name")
        city=c2.text_input("City")
        phone=c1.text_input("Phone")
        email=c2.text_input("Email")
        if st.form_submit_button("➕ Save customer"):
            if not name.strip() or not city.strip(): st.error("Customer name and city are required.")
            else:
                row={"customer_id":next_id("CUS",customers,"customer_id"),"customer_name":name.strip(),"city":city.strip(),"phone":phone,"email":email}
                data["customers"]=pd.concat([customers,pd.DataFrame([row])],ignore_index=True); persist("customers"); st.rerun()
    if len(customers):
        with st.form("edit_customer"):
            st.markdown("#### Update a customer")
            cid=st.selectbox("Select customer",customers.customer_id.astype(str))
            ix=customers[customers.customer_id.astype(str)==cid].iloc[0]
            newname=st.text_input("Name",str(ix.customer_name)); newcity=st.text_input("City",str(ix.city))
            if st.form_submit_button("Update customer"):
                data["customers"].loc[data["customers"].customer_id.astype(str)==cid,["customer_name","city"]]=[newname,newcity]
                persist("customers"); st.rerun()

with tabs[2]:
    st.subheader("Customer order management")
    st.dataframe(orders,use_container_width=True,hide_index=True)
    with st.form("new_order"):
        st.markdown("#### Create customer order")
        c1,c2,c3=st.columns(3)
        cust=c1.selectbox("Customer",customers.customer_id.astype(str).tolist() if len(customers) else [])
        sku=c2.selectbox("Product / SKU",products.sku.astype(str).tolist() if len(products) else [])
        wh=c3.selectbox("Warehouse",data["warehouses"].warehouse_id.astype(str).tolist() if len(data["warehouses"]) else [])
        units=c1.number_input("Quantity (units)",min_value=1,value=10,step=1)
        due=c2.date_input("Required delivery date",value=TODAY+timedelta(days=3))
        status=c3.selectbox("Order status",["New","Preparing","In transit","Delivered","Delayed"])
        cost=st.number_input("Estimated transport cost (MAD)",min_value=0.0,value=0.0,step=50.0)
        if st.form_submit_button("Create order"):
            if not cust or not sku or not wh: st.error("Add customers, products and warehouses first.")
            else:
                row={"order_id":next_id("ORD",orders,"order_id"),"customer_id":cust,"sku":sku,"warehouse_id":wh,"units":int(units),"order_date":str(TODAY),"due_date":str(due),"status":status,"transport_cost_mad":cost}
                data["orders"]=pd.concat([orders,pd.DataFrame([row])],ignore_index=True); persist("orders"); st.rerun()
    if len(orders):
        with st.form("update_order"):
            st.markdown("#### Update order status")
            oid=st.selectbox("Order ID",orders.order_id.astype(str))
            current=orders[orders.order_id.astype(str)==oid].iloc[0]
            newstatus=st.selectbox("New status",["New","Preparing","In transit","Delivered","Delayed"],index=["New","Preparing","In transit","Delivered","Delayed"].index(current.status) if current.status in ["New","Preparing","In transit","Delivered","Delayed"] else 0)
            if st.form_submit_button("Update status"):
                data["orders"].loc[data["orders"].order_id.astype(str)==oid,"status"]=newstatus; persist("orders"); st.rerun()

with tabs[3]:
    st.subheader("Inventory and warehouse operations")
    st.dataframe(products,use_container_width=True,hide_index=True)
    st.markdown("#### Receive or issue stock")
    if len(products):
        with st.form("stock_move"):
            selected=st.selectbox("SKU",products.sku.astype(str))
            movement=st.radio("Movement",["Receive stock","Issue stock"],horizontal=True)
            qty=st.number_input("Quantity",min_value=1,value=10,step=1)
            if st.form_submit_button("Post stock movement"):
                idx=data["products"].index[data["products"].sku.astype(str)==selected][0]
                old=float(data["products"].at[idx,"on_hand"])
                if movement=="Issue stock" and qty>old: st.error(f"Insufficient stock. Available: {old:g}")
                else:
                    data["products"].at[idx,"on_hand"]=old+(qty if movement=="Receive stock" else -qty)
                    persist("products"); st.rerun()
    st.markdown("#### Warehouse register")
    st.dataframe(data["warehouses"],use_container_width=True,hide_index=True)
    with st.expander("Add a product"):
        with st.form("add_product"):
            sku_new=st.text_input("Unique SKU"); pname=st.text_input("Product name"); cat=st.text_input("Category")
            supp=st.text_input("Supplier ID (optional)"); whnew=st.text_input("Warehouse ID")
            unitcost=st.number_input("Unit cost MAD",min_value=0.0); reorder=st.number_input("Reorder point",min_value=0); safety=st.number_input("Safety stock",min_value=0); onhand=st.number_input("Opening stock",min_value=0)
            if st.form_submit_button("Save product"):
                if not sku_new or not pname or sku_new in products.sku.astype(str).tolist(): st.error("Enter a unique SKU and product name.")
                else:
                    row={"sku":sku_new,"product_name":pname,"category":cat,"supplier_id":supp,"unit_cost_mad":unitcost,"reorder_point":reorder,"safety_stock":safety,"on_hand":onhand,"warehouse_id":whnew}
                    data["products"]=pd.concat([products,pd.DataFrame([row])],ignore_index=True); persist("products"); st.rerun()

with tabs[4]:
    st.subheader("Procurement and suppliers")
    st.markdown("#### Suppliers"); st.dataframe(data["suppliers"],use_container_width=True,hide_index=True)
    st.markdown("#### Purchase orders"); st.dataframe(pos,use_container_width=True,hide_index=True)
    with st.form("new_po"):
        st.markdown("#### Create purchase order")
        c1,c2,c3=st.columns(3)
        sup=c1.selectbox("Supplier",data["suppliers"].supplier_id.astype(str).tolist() if len(data["suppliers"]) else [])
        psku=c2.selectbox("SKU",products.sku.astype(str).tolist() if len(products) else [])
        pwh=c3.selectbox("Destination warehouse",data["warehouses"].warehouse_id.astype(str).tolist() if len(data["warehouses"]) else [])
        q=c1.number_input("Quantity",min_value=1,value=100); expected=c2.date_input("Expected arrival",value=TODAY+timedelta(days=7)); pstatus=c3.selectbox("PO status",["Draft","Sent (simulated)","Confirmed","In transit","Received","Late"])
        if st.form_submit_button("Create purchase order"):
            if not sup or not psku or not pwh: st.error("Add supplier, product and warehouse first.")
            else:
                row={"po_id":next_id("PO",pos,"po_id"),"supplier_id":sup,"sku":psku,"warehouse_id":pwh,"quantity":int(q),"order_date":str(TODAY),"expected_date":str(expected),"status":pstatus}
                data["purchase_orders"]=pd.concat([pos,pd.DataFrame([row])],ignore_index=True); persist("purchase_orders"); st.rerun()
    if len(pos):
        with st.form("receive_po"):
            poid=st.selectbox("Purchase order to receive",pos.po_id.astype(str))
            if st.form_submit_button("Mark received + add stock"):
                po=data["purchase_orders"][data["purchase_orders"].po_id.astype(str)==poid].iloc[0]
                ix=data["products"].index[data["products"].sku.astype(str)==str(po.sku)]
                if len(ix):
                    data["products"].at[ix[0],"on_hand"]=float(data["products"].at[ix[0],"on_hand"])+float(po.quantity)
                    data["purchase_orders"].loc[data["purchase_orders"].po_id.astype(str)==poid,"status"]="Received"
                    persist("products"); persist("purchase_orders"); st.rerun()
                else: st.error("The SKU on this purchase order does not exist in the product master.")

with tabs[5]:
    st.subheader("Deliveries and fleet")
    st.markdown("#### Vehicles"); st.dataframe(data["vehicles"],use_container_width=True,hide_index=True)
    st.markdown("#### Delivery register"); st.dataframe(data["deliveries"],use_container_width=True,hide_index=True)
    with st.form("new_delivery"):
        did=st.text_input("Delivery ID (example DEL-1001)")
        oid=st.selectbox("Related order",orders.order_id.astype(str).tolist() if len(orders) else [])
        vid=st.selectbox("Vehicle",data["vehicles"].vehicle_id.astype(str).tolist() if len(data["vehicles"]) else [])
        pdate=st.date_input("Planned delivery",value=TODAY+timedelta(days=2))
        dstatus=st.selectbox("Delivery status",["Planned","Preparing","Dispatched","Delivered","Delayed"])
        if st.form_submit_button("Create delivery"):
            if not did or did in data["deliveries"].delivery_id.astype(str).tolist(): st.error("Enter a unique delivery ID.")
            elif not oid or not vid: st.error("Create an order and vehicle first.")
            else:
                row={"delivery_id":did,"order_id":oid,"vehicle_id":vid,"planned_date":str(pdate),"status":dstatus,"actual_date":None}
                data["deliveries"]=pd.concat([data["deliveries"],pd.DataFrame([row])],ignore_index=True); persist("deliveries"); st.rerun()

with tabs[6]:
    st.subheader("Excel import and export centre")
    st.info("Download a template, fill it in Excel, then upload the completed workbook. Imports are checked before replacing or merging records.")
    table=st.selectbox("Choose data type",TABLES)
    st.download_button(f"⬇️ Download {table.replace('_',' ')} Excel template",xlsx_bytes(pd.DataFrame(columns=REQUIRED[table]),table),f"logistiq_{table}_template.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    upload=st.file_uploader("Upload .xlsx or .csv file",type=["xlsx","csv"],key="data_upload")
    strategy=st.radio("Import method",["Append new rows","Replace this table"],horizontal=True)
    if upload and st.button("Validate and import"):
        try:
            incoming=pd.read_excel(upload) if upload.name.lower().endswith(".xlsx") else pd.read_csv(upload)
            err=validate_import(table,incoming)
            if err: st.error(err)
            else:
                incoming=incoming.reindex(columns=list(dict.fromkeys(list(data[table].columns)+list(incoming.columns))))
                if strategy=="Append new rows":
                    combined=pd.concat([data[table],incoming],ignore_index=True)
                    key=REQUIRED[table][0]
                    if combined[key].duplicated().any(): st.error(f"Import cancelled: duplicate {key} values already exist. Use Replace or correct the file.")
                    else: data[table]=combined; persist(table); st.success(f"Imported {len(incoming)} rows.")
                else:
                    data[table]=incoming; persist(table); st.success(f"Replaced {table} with {len(incoming)} rows.")
                st.rerun()
        except Exception as e: st.error(f"Could not read file: {e}")
    st.markdown("#### Export current company records")
    for t in TABLES:
        st.download_button(f"Export {t.replace('_',' ').title()} (.xlsx)",xlsx_bytes(data[t],t),f"logistiq_{t}.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",key=f"export_{t}")

with tabs[7]:
    st.subheader("Logistics manager training academy")
    cases={
    "Inventory shortage":("SKU-002 has 95 units on hand, reorder point 120, safety stock 90. A customer order requests 95 units. An open PO for 250 units is expected in 5 days; supplier lead time is 8 days.",["available stock","reserved stock","safety stock","open purchase orders","demand during lead time","replenishment quantity"]),
    "Delivery delay":("A key customer's delivery is delayed and a promotion is at risk.",["shipment status","root cause","revised ETA","customer impact","recovery options","additional cost"]),
    "Supplier selection":("Supplier A offers a lower price but weak on-time performance. Supplier B costs more but is more reliable.",["total cost","quality","lead time","reliability","criticality","risk"]),
    "Transport cost review":("Transport spend has increased while order volumes remain similar.",["distance","load factor","fuel","vehicle capacity","route","cost per delivered unit"])}
    case=st.selectbox("Select a training case",list(cases))
    st.info(cases[case][0]); st.write("**Assignment:** Explain your decision and the data you would check.")
    answer=st.text_area("Your management decision",height=160)
    if st.button("Review my decision"):
        terms=cases[case][1]; found=[x for x in terms if x in answer.lower()]
        st.success(f"You covered {len(found)} of {len(terms)} key concepts.")
        st.write("Covered:",", ".join(found) if found else "Add more operational detail.")
        st.write("Consider:",", ".join([x for x in terms if x not in found]))

with tabs[8]:
    st.subheader("Management reports")
    st.write("Download a consolidated workbook containing all current registers.")
    out=io.BytesIO()
    with pd.ExcelWriter(out,engine="openpyxl") as writer:
        for t in TABLES: data[t].to_excel(writer,index=False,sheet_name=t[:31])
        summary=pd.DataFrame([
        ["Customers",len(customers)],["Orders",len(orders)],["Low-stock SKUs",len(low)],["Delayed orders",len(delayed)]],
        columns=["KPI","Value"])
        summary.to_excel(writer,index=False,sheet_name="KPI Summary")
    st.download_button("📊 Download complete management workbook",out.getvalue(),"LOGISTIQ_AI_management_report.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    st.caption("Training data is fictional. Verify data before using any real-world operational decisions.")
