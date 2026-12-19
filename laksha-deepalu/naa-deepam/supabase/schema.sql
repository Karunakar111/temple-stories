-- Run once in the Supabase SQL editor.
create table if not exists dedications (
  id uuid primary key default gen_random_uuid(),
  seq bigint generated always as identity,
  created_at timestamptz not null default now(),
  relation text not null,
  name text check (name is null or char_length(name) <= 24),
  town text check (town is null or char_length(town) <= 24),   -- id from lib/towns.ts, optional
  lamp_rank int not null check (lamp_rank between 0 and 1299),
  hidden boolean not null default false          -- set true to remove a dedication (moderation or on request)
);
alter table dedications add column if not exists town text check (town is null or char_length(town) <= 24);
create index if not exists dedications_visible on dedications (hidden, created_at desc);
create index if not exists dedications_town on dedications (town) where hidden = false;

create table if not exists settings (key text primary key, value text not null);
insert into settings (key, value) values
  ('followers', '10964'),
  ('episode_url', 'https://www.instagram.com/gudikathalu/'),   -- change each evening to that day's reel link
  ('episode_label', 'ఈరోజు ఎపిసోడ్ చూడండి')
on conflict (key) do nothing;

-- No public access: the website talks to the database only through its own server with the service key.
alter table dedications enable row level security;
alter table settings enable row level security;
