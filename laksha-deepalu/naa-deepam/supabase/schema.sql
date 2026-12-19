-- Run once in the Supabase SQL editor.
create table if not exists dedications (
  id uuid primary key default gen_random_uuid(),
  seq bigint generated always as identity,
  created_at timestamptz not null default now(),
  relation text not null,
  name text check (name is null or char_length(name) <= 24),
  lamp_rank int not null check (lamp_rank between 0 and 1299),
  hidden boolean not null default false          -- set true to remove a dedication (moderation or on request)
);
create index if not exists dedications_visible on dedications (hidden, created_at desc);

create table if not exists settings (key text primary key, value text not null);
insert into settings (key, value) values ('followers', '10964') on conflict (key) do nothing;

-- No public access: the website talks to the database only through its own server with the service key.
alter table dedications enable row level security;
alter table settings enable row level security;
