-- Run once in Supabase > SQL Editor
create table if not exists records (tbl text primary key, rows jsonb not null);
alter table records enable row level security;
