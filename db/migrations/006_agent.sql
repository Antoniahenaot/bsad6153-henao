-- DRAFT: apply once as setup role only after separate approval and preflight.
-- Requires the existing IGAC schema, sync_runs, and app_reader. Names must be unused.
-- No password is included. Set one privately only after permission verification.
begin;
-- Milestone 6: proposal metadata only; no source table alterations.
create table igac.agent_runs (
    run_id bigint generated always as identity primary key,
    started_at timestamptz not null default now(),
    finished_at timestamptz,
    status text not null default 'running'
        check (status in ('running', 'success', 'declined', 'failed')),
    goal text not null check (length(goal) between 1 and 200),
    steps jsonb not null default '[]'::jsonb
        check (jsonb_typeof(steps) = 'array' and jsonb_array_length(steps) <= 8),
    tokens_in integer not null default 0 check (tokens_in >= 0),
    tokens_out integer not null default 0 check (tokens_out >= 0),
    cost_usd numeric(12,8) not null default 0 check (cost_usd >= 0),
    paid_equivalent_usd numeric(12,8) not null default 0 check (paid_equivalent_usd >= 0),
    check (finished_at is null or finished_at >= started_at),
    check ((status = 'running' and finished_at is null)
        or (status <> 'running' and finished_at is not null))
);
create table igac.agent_proposals (
    proposal_id bigint generated always as identity primary key,
    run_id bigint not null unique references igac.agent_runs(run_id),
    created_at timestamptz not null default now(),
    content text not null check (length(content) between 1 and 12000),
    evidence jsonb not null check (jsonb_typeof(evidence) = 'object'),
    status text not null default 'pending'
        check (status in ('pending', 'accepted', 'rejected')),
    reviewed_at timestamptz,
    reviewer_note text,
    check ((status = 'pending' and reviewed_at is null and reviewer_note is null)
        or (status in ('accepted', 'rejected') and reviewed_at is not null
            and reviewer_note is not null and length(btrim(reviewer_note)) between 1 and 500)),
    check (reviewed_at is null or reviewed_at >= created_at)
);
create index agent_runs_started_idx on igac.agent_runs(started_at desc);
create index agent_proposals_pending_idx on igac.agent_proposals(status, created_at desc);
revoke all on igac.agent_runs, igac.agent_proposals from public, anon, authenticated;
revoke all on sequence igac.agent_runs_run_id_seq, igac.agent_proposals_proposal_id_seq
    from public, anon, authenticated;
create role agent_writer login noinherit nosuperuser nocreatedb nocreaterole noreplication nobypassrls;
grant usage on schema igac to agent_writer;
grant select on igac.cadastral_snapshots, igac.parcels, igac.buildings,
    igac.agent_runs, igac.agent_proposals to agent_writer;
grant insert, update on igac.agent_runs to agent_writer;
grant insert (run_id, content, evidence) on igac.agent_proposals to agent_writer;
grant select on igac.agent_runs, igac.agent_proposals to app_reader;
grant update (status, reviewed_at, reviewer_note) on igac.agent_proposals to app_reader;
grant select on igac.sync_runs to agent_writer;
-- GENERATED ALWAYS identity IDs need no direct sequence grant for these inserts.
-- Do not change shared PUBLIC database privileges or unrelated schemas.
commit;
