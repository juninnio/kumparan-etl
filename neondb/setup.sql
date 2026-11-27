/*Create a role in NeonDB*/

GRANT USAGE ON SCHEMA public TO airbyte;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO airbyte;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO airbyte;

GRANT ALL PRIVILEGES ON SCHEMA public TO opencode;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO opencode;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL PRIVILEGES ON TABLES TO opencode;

SELECT pg_create_logical_replication_slot('airbyte_slot', 'pgoutput');