-- db/schema.sql: your database design (Week 2), extended in Weeks 3 and 6.
--
-- Design on paper first, using docs/data_dictionary.md, then build it here.
-- Required (see the Week 2 page):
--   * at least 3 related tables that match the real entities in your data
--   * a primary key on every table; keep the source's natural ID with a UNIQUE constraint
--   * foreign keys for every relationship
--   * real data types (timestamptz, integer, numeric, text), not text for everything
--   * NOT NULL and CHECK constraints that encode what you learned about the data
--   * audit columns on every table: first_seen_at and last_updated_at
--
-- Week 3 adds sync_runs. Week 6 adds agent_runs and agent_proposals.
-- Use identity columns (generated always as identity) for IDs you create yourself.
--
begin;

create schema igac;
revoke all on schema igac from public, anon, authenticated;

-- One snapshot represents one saved IGAC download.
create table igac.cadastral_snapshots (
    snapshot_id        bigint generated always as identity primary key,
    source_run_id      text not null unique check (source_run_id ~ '[^[:space:]]'),
    release_date       date not null,
    fetched_at         timestamptz not null,
    municipality_code  text not null check (municipality_code ~ '^[0-9]{5}$'),
    land_layer_url     text not null check (land_layer_url ~ '[^[:space:]]'),
    building_layer_url text not null check (building_layer_url ~ '[^[:space:]]'),
    geometry_srid      integer not null check (geometry_srid = 3857),
    first_seen_at      timestamptz not null default now(),
    last_updated_at    timestamptz not null default now()
);

create table igac.parcels (
    parcel_id       bigint generated always as identity primary key,
    snapshot_id     bigint not null references igac.cadastral_snapshots (snapshot_id),
    object_id       bigint not null check (object_id > 0),
    codigo          text not null check (codigo ~ '^[0-9]{30}$'),
    manzana_codigo  text,
    codigo_anterior text,
    department_code text,
    shape_area      double precision,
    shape_length    double precision,
    geometry        jsonb,
    first_seen_at   timestamptz not null default now(),
    last_updated_at timestamptz not null default now(),
    unique (snapshot_id, object_id),
    unique (snapshot_id, codigo)
);

create table igac.buildings (
    building_id       bigint generated always as identity primary key,
    snapshot_id       bigint not null,
    object_id         bigint not null check (object_id > 0),
    codigo            text not null check (codigo ~ '^[0-9]{30}$'),
    terreno_codigo    text not null check (terreno_codigo ~ '^[0-9]{30}$'),
    construction_type text not null check (construction_type ~ '[^[:space:]]'),
    shape_area        double precision,
    shape_length      double precision,
    geometry          jsonb,
    first_seen_at     timestamptz not null default now(),
    last_updated_at   timestamptz not null default now(),
    unique (snapshot_id, object_id),
    foreign key (snapshot_id, terreno_codigo)
        references igac.parcels (snapshot_id, codigo)
);

create index buildings_parcel_idx on igac.buildings (snapshot_id, terreno_codigo);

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

revoke all on all tables in schema igac from public, anon, authenticated;
revoke all on all sequences in schema igac from public, anon, authenticated;

commit;

-- Geometry stores the source ArcGIS JSON. The snapshot records its SRID.
-- On updates, the loader preserves first_seen_at and sets last_updated_at.
