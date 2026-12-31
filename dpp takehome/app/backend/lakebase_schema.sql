CREATE TABLE IF NOT EXISTS movies (
  movie_id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  rating TEXT NOT NULL,
  score DOUBLE PRECISION NOT NULL,
  runtime_minutes INT NOT NULL,
  genre TEXT NOT NULL,
  synopsis TEXT NOT NULL,
  "cast" TEXT NOT NULL,
  poster_tone TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS theaters (
  theater_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  city TEXT NOT NULL,
  state TEXT NOT NULL,
  distance TEXT
);

CREATE TABLE IF NOT EXISTS showtimes (
  showtime_id TEXT PRIMARY KEY,
  movie_id TEXT NOT NULL,
  theater_id TEXT NOT NULL,
  theater_name TEXT NOT NULL,
  screen_name TEXT NOT NULL,
  starts_at TIMESTAMPTZ NOT NULL,
  base_price NUMERIC(10,2) NOT NULL,
  availability_status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS seat_map (
  showtime_id TEXT NOT NULL,
  seat_id TEXT NOT NULL,
  row_label TEXT NOT NULL,
  seat_number INT NOT NULL,
  seat_type TEXT NOT NULL,
  price NUMERIC(10,2) NOT NULL,
  PRIMARY KEY (showtime_id, seat_id)
);

CREATE TABLE IF NOT EXISTS seat_holds (
  hold_id UUID PRIMARY KEY,
  showtime_id TEXT NOT NULL,
  seat_id TEXT NOT NULL,
  customer_session_id TEXT NOT NULL,
  expires_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (showtime_id, seat_id)
);

CREATE TABLE IF NOT EXISTS bookings (
  booking_id UUID PRIMARY KEY,
  showtime_id TEXT NOT NULL,
  customer_name TEXT NOT NULL,
  customer_email TEXT NOT NULL,
  booking_status TEXT NOT NULL,
  total_amount NUMERIC(10,2) NOT NULL,
  idempotency_key TEXT NOT NULL UNIQUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS booking_seats (
  booking_seat_id UUID PRIMARY KEY,
  booking_id UUID NOT NULL REFERENCES bookings(booking_id),
  showtime_id TEXT NOT NULL,
  seat_id TEXT NOT NULL,
  price NUMERIC(10,2) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (showtime_id, seat_id)
);

CREATE INDEX IF NOT EXISTS idx_booking_seats_showtime
  ON booking_seats(showtime_id);

CREATE INDEX IF NOT EXISTS idx_seat_holds_expiry
  ON seat_holds(expires_at);

INSERT INTO movies (movie_id, title, rating, score, runtime_minutes, genre, synopsis, "cast", poster_tone)
VALUES
  ('galactic-odyssey', 'Galactic Odyssey', 'PG-13', 4.5, 138, 'Sci-Fi Adventure', 'A deep-space crew races across fractured colonies to prevent a signal from waking an ancient machine.', 'Mara Chen, Idris Vale, Tomas Rook', 'poster-space'),
  ('neon-river', 'Neon River', 'R', 4.7, 122, 'Thriller', 'A detective follows a chain of impossible clues through a city built on secrets and surveillance.', 'June Arata, Luis Marin', 'poster-neon'),
  ('apex-legends', 'Apex Legends', 'PG-13', 4.1, 114, 'Action', 'Competing squads enter a high-stakes arena where alliance, sabotage, and survival collide.', 'Nora Pierce, Malik Stone', 'poster-action')
ON CONFLICT (movie_id) DO UPDATE SET
  title = EXCLUDED.title,
  rating = EXCLUDED.rating,
  score = EXCLUDED.score,
  runtime_minutes = EXCLUDED.runtime_minutes,
  genre = EXCLUDED.genre,
  synopsis = EXCLUDED.synopsis,
  "cast" = EXCLUDED."cast",
  poster_tone = EXCLUDED.poster_tone;

INSERT INTO theaters (theater_id, name, city, state, distance)
VALUES
  ('amc-empire', 'AMC Empire 25', 'New York', 'NY', '2.5 mi'),
  ('regal-ewalk', 'Regal E-Walk', 'New York', 'NY', '2.8 mi'),
  ('village-east', 'Village East by Angelika', 'New York', 'NY', '3.4 mi')
ON CONFLICT (theater_id) DO UPDATE SET
  name = EXCLUDED.name,
  city = EXCLUDED.city,
  state = EXCLUDED.state,
  distance = EXCLUDED.distance;

INSERT INTO showtimes (showtime_id, movie_id, theater_id, theater_name, screen_name, starts_at, base_price, availability_status)
VALUES
  ('st-amc-1700', 'galactic-odyssey', 'amc-empire', 'AMC Empire 25', 'Auditorium 7', '2026-08-29T17:00:00Z', 18.00, 'Available'),
  ('st-amc-2000', 'galactic-odyssey', 'amc-empire', 'AMC Empire 25', 'IMAX', '2026-08-29T20:00:00Z', 21.00, 'Filling Fast'),
  ('st-regal-1830', 'galactic-odyssey', 'regal-ewalk', 'Regal E-Walk', 'Premium Recliner', '2026-08-29T18:30:00Z', 19.00, 'Available'),
  ('st-neon-1900', 'neon-river', 'village-east', 'Village East by Angelika', 'Screen 2', '2026-08-29T19:00:00Z', 17.00, 'Available'),
  ('st-apex-2130', 'apex-legends', 'amc-empire', 'AMC Empire 25', 'Dolby Cinema', '2026-08-29T21:30:00Z', 20.00, 'Filling Fast')
ON CONFLICT (showtime_id) DO UPDATE SET
  movie_id = EXCLUDED.movie_id,
  theater_id = EXCLUDED.theater_id,
  theater_name = EXCLUDED.theater_name,
  screen_name = EXCLUDED.screen_name,
  starts_at = EXCLUDED.starts_at,
  base_price = EXCLUDED.base_price,
  availability_status = EXCLUDED.availability_status;

WITH seats AS (
  SELECT st.showtime_id, row_label, seat_number
  FROM showtimes st
  CROSS JOIN unnest(ARRAY['A','B','C','D','E','F','G']) AS rows(row_label)
  CROSS JOIN generate_series(1, 14) AS seat_number
)
INSERT INTO seat_map (showtime_id, seat_id, row_label, seat_number, seat_type, price)
SELECT
  showtime_id,
  row_label || seat_number::text AS seat_id,
  row_label,
  seat_number,
  CASE WHEN row_label IN ('E', 'F', 'G') AND seat_number BETWEEN 4 AND 11 THEN 'Premium Recliner' ELSE 'Standard' END AS seat_type,
  CASE WHEN row_label IN ('E', 'F', 'G') AND seat_number BETWEEN 4 AND 11 THEN 22.00 ELSE 18.00 END AS price
FROM seats
ON CONFLICT (showtime_id, seat_id) DO UPDATE SET
  row_label = EXCLUDED.row_label,
  seat_number = EXCLUDED.seat_number,
  seat_type = EXCLUDED.seat_type,
  price = EXCLUDED.price;
