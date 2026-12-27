CREATE TABLE animals (
    id serial PRIMARY KEY,
    species text NOT NULL,
    status text NOT NULL,
    note text NOT NULL,
    logged_on timestamptz NOT NULL DEFAULT now()
);

INSERT INTO animals (species, status, note) VALUES
  ('kestrel',      'recovering', 'fractured wing, splinted and on the mend'),
  ('hedgehog',     'critical',   'dehydrated, warming pad applied'),
  ('barn owl',     'recovering', 'head trauma, vision slowly returning'),
  ('pipistrelle',  'recovering', 'wing membrane tear healing well'),
  ('badger',       'stable',     'TICKET-1143 -- not a bird, re-check intake'),
  ('fox cub',      'critical',   'orphaned, bottle feeding every 2 hours');
