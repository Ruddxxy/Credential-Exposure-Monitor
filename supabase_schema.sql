-- Enable UUID extension
create extension if not exists "uuid-ossp";

-- Users table (Simplified for MVP, replacing GoTrue for tighter Streamlit integration)
create table if not exists users (
    id uuid primary key default uuid_generate_v4(),
    email text unique not null,
    password_hash text not null,
    role text default 'user' check (role in ('user', 'admin')),
    created_at timestamptz default now(),
    last_login timestamptz
);

-- Row Level Security (RLS)
alter table users enable row level security;

-- Policies (Basic)
create policy "Users can view their own data" on users
    for select using (auth.uid() = id);
