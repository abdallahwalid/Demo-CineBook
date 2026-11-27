CREATE TABLE IF NOT EXISTS movie (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    synopsis TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS auditorium (
    id INTEGER PRIMARY KEY,
    display_name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS screening (
    id INTEGER PRIMARY KEY,
    movie_id INTEGER NOT NULL REFERENCES movie(id),
    auditorium_id INTEGER NOT NULL REFERENCES auditorium(id),
    start_instant INTEGER NOT NULL,
    UNIQUE (id, auditorium_id)
);
CREATE TABLE IF NOT EXISTS seat (
    id INTEGER PRIMARY KEY,
    auditorium_id INTEGER NOT NULL REFERENCES auditorium(id),
    row_label TEXT NOT NULL,
    seat_number INTEGER NOT NULL CHECK (seat_number > 0),
    UNIQUE (auditorium_id, row_label, seat_number),
    UNIQUE (id, auditorium_id)
);
CREATE TABLE IF NOT EXISTS reservation (
    id INTEGER PRIMARY KEY,
    screening_id INTEGER NOT NULL REFERENCES screening(id),
    booking_reference TEXT NOT NULL UNIQUE,
    confirmation_attempt_id TEXT NOT NULL UNIQUE,
    guest_session_id TEXT NOT NULL,
    confirmation_instant INTEGER NOT NULL,
    UNIQUE (id, screening_id)
);
CREATE TABLE IF NOT EXISTS ticket (
    reservation_id INTEGER NOT NULL,
    screening_id INTEGER NOT NULL,
    seat_id INTEGER NOT NULL,
    auditorium_id INTEGER NOT NULL,
    PRIMARY KEY (screening_id, seat_id),
    FOREIGN KEY (reservation_id, screening_id) REFERENCES reservation(id, screening_id),
    FOREIGN KEY (screening_id, auditorium_id) REFERENCES screening(id, auditorium_id),
    FOREIGN KEY (seat_id, auditorium_id) REFERENCES seat(id, auditorium_id)
);
CREATE TABLE IF NOT EXISTS demo_seed (
    id INTEGER PRIMARY KEY CHECK (id = 1)
);
