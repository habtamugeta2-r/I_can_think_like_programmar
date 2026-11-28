-- Starter schema for challenge 04120 — index types: B-tree, hash, composite, covering.
CREATE TABLE IF NOT EXISTS items (id SERIAL PRIMARY KEY, name TEXT, qty INT);
INSERT INTO items (name, qty) VALUES ('a', 1), ('b', 2) ON CONFLICT DO NOTHING;
