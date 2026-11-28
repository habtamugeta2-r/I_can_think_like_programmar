-- Starter schema for challenge 04220 — schema design: entities, relationships, cardinality.
CREATE TABLE IF NOT EXISTS items (id SERIAL PRIMARY KEY, name TEXT, qty INT);
INSERT INTO items (name, qty) VALUES ('a', 1), ('b', 2) ON CONFLICT DO NOTHING;
