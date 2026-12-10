-- LOGISTIQ AI V4 Supabase setup
-- Run this entire script in Supabase SQL Editor.
create table if not exists public.customers (
 customer_id text primary key, customer_name text not null, city text not null,
 phone text, email text);
create table if not exists public.products (
 sku text primary key, product_name text not null, category text, supplier_id text,
 unit_cost_mad numeric default 0, reorder_point numeric default 0,
 safety_stock numeric default 0, on_hand numeric default 0, warehouse_id text);
create table if not exists public.warehouses (
 warehouse_id text primary key, warehouse_name text not null, city text not null,
 capacity_units numeric default 0);
create table if not exists public.suppliers (
 supplier_id text primary key, supplier_name text not null, city text,
 on_time_pct numeric, lead_time_days numeric);
create table if not exists public.orders (
 order_id text primary key, customer_id text, sku text, warehouse_id text,
 units numeric default 0, order_date date, due_date date, status text,
 transport_cost_mad numeric default 0);
create table if not exists public.purchase_orders (
 po_id text primary key, supplier_id text, sku text, warehouse_id text,
 quantity numeric default 0, order_date date, expected_date date, status text);
create table if not exists public.vehicles (
 vehicle_id text primary key, vehicle_name text not null, status text,
 capacity_kg numeric default 0, current_city text);
create table if not exists public.deliveries (
 delivery_id text primary key, order_id text, vehicle_id text,
 planned_date date, status text, actual_date date);

-- Enable Row Level Security. For this personal learning project, allow anon access
-- only if you understand that anyone with the public app key can access these demo tables.
alter table public.customers enable row level security;
alter table public.products enable row level security;
alter table public.warehouses enable row level security;
alter table public.suppliers enable row level security;
alter table public.orders enable row level security;
alter table public.purchase_orders enable row level security;
alter table public.vehicles enable row level security;
alter table public.deliveries enable row level security;

-- Personal learning/demo deployment policy. Do NOT use this open policy for sensitive or
-- real company/customer data. For production, add authentication and per-user/org policies.
create policy "demo read customers" on public.customers for select to anon using (true);
create policy "demo insert customers" on public.customers for insert to anon with check (true);
create policy "demo update customers" on public.customers for update to anon using (true) with check (true);
create policy "demo read products" on public.products for select to anon using (true);
create policy "demo write products" on public.products for all to anon using (true) with check (true);
create policy "demo read warehouses" on public.warehouses for select to anon using (true);
create policy "demo write warehouses" on public.warehouses for all to anon using (true) with check (true);
create policy "demo read suppliers" on public.suppliers for select to anon using (true);
create policy "demo write suppliers" on public.suppliers for all to anon using (true) with check (true);
create policy "demo read orders" on public.orders for select to anon using (true);
create policy "demo write orders" on public.orders for all to anon using (true) with check (true);
create policy "demo read purchase_orders" on public.purchase_orders for select to anon using (true);
create policy "demo write purchase_orders" on public.purchase_orders for all to anon using (true) with check (true);
create policy "demo read vehicles" on public.vehicles for select to anon using (true);
create policy "demo write vehicles" on public.vehicles for all to anon using (true) with check (true);
create policy "demo read deliveries" on public.deliveries for select to anon using (true);
create policy "demo write deliveries" on public.deliveries for all to anon using (true) with check (true);
