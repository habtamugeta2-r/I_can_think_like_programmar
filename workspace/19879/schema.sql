-- Starter schema for challenge 19879 — performance guarantees and tail-latency budgets.
CREATE TABLE IF NOT EXISTS items (id SERIAL PRIMARY KEY, name TEXT, qty INT);
INSERT INTO items (name, qty) VALUES ('a', 1), ('b', 2) ON CONFLICT DO NOTHING;
