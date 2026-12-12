-- Run this once in your Supabase project's SQL Editor.
-- Use only the project's anon/publishable key in Streamlit secrets, never service_role.

create table if not exists public.user_history (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
    created_at timestamptz not null default now(),
    brief jsonb not null,
    text text not null,
    note text not null default ''
);

create index if not exists user_history_owner_created_idx
    on public.user_history (user_id, created_at desc, id desc);

alter table public.user_history enable row level security;

drop policy if exists "Users read their own history" on public.user_history;
create policy "Users read their own history"
    on public.user_history for select
    using ((select auth.uid()) = user_id);

drop policy if exists "Users add their own history" on public.user_history;
create policy "Users add their own history"
    on public.user_history for insert
    with check ((select auth.uid()) = user_id);

grant select, insert on public.user_history to authenticated;

create or replace function public.trim_user_history()
returns trigger
language plpgsql
security definer
set search_path = public, pg_temp
as $$
begin
    perform pg_advisory_xact_lock(hashtextextended(new.user_id::text, 0));
    delete from public.user_history
    where id in (
        select id
        from public.user_history
        where user_id = new.user_id
        order by created_at desc, id desc
        offset 50
    );
    return null;
end;
$$;

revoke all on function public.trim_user_history() from public, anon, authenticated;

drop trigger if exists user_history_keep_latest_50 on public.user_history;
create trigger user_history_keep_latest_50
    after insert on public.user_history
    for each row execute function public.trim_user_history();

create table if not exists public.user_reviews (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
    created_at timestamptz not null default now(),
    review jsonb not null
);

create index if not exists user_reviews_owner_created_idx
    on public.user_reviews (user_id, created_at desc, id desc);

alter table public.user_reviews enable row level security;

drop policy if exists "Users read their own reviews" on public.user_reviews;
create policy "Users read their own reviews"
    on public.user_reviews for select
    using ((select auth.uid()) = user_id);

drop policy if exists "Users add their own reviews" on public.user_reviews;
create policy "Users add their own reviews"
    on public.user_reviews for insert
    with check ((select auth.uid()) = user_id);

grant select, insert on public.user_reviews to authenticated;
