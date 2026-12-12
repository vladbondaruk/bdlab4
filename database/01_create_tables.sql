CREATE SCHEMA IF NOT EXISTS cinema;
SET search_path TO cinema;

CREATE TABLE genres (
    genre_id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL
);

CREATE TABLE movies (
    movie_id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    release_year INTEGER NOT NULL CHECK (release_year >= 1895),
    duration_min INTEGER NOT NULL CHECK (duration_min > 0 AND duration_min <= 600),
    age_rating VARCHAR(5) NOT NULL DEFAULT '0+' CHECK (age_rating IN ('0+', '6+', '12+', '16+', '18+')),
    country VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE movie_genres (
    movie_id INTEGER NOT NULL REFERENCES movies(movie_id) ON DELETE CASCADE,
    genre_id INTEGER NOT NULL REFERENCES genres(genre_id) ON DELETE RESTRICT,
    PRIMARY KEY (movie_id, genre_id)
);

CREATE TABLE halls (
    hall_id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    hall_type VARCHAR(10) NOT NULL DEFAULT '2D' CHECK (hall_type IN ('2D', '3D', 'IMAX', 'VIP')),
    rows_count INTEGER NOT NULL CHECK (rows_count > 0),
    seats_per_row INTEGER NOT NULL CHECK (seats_per_row > 0)
);

CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20),
    registered_at DATE DEFAULT CURRENT_DATE
);

CREATE TABLE screenings (
    screening_id SERIAL PRIMARY KEY,
    movie_id INTEGER NOT NULL REFERENCES movies(movie_id) ON DELETE RESTRICT,
    hall_id INTEGER NOT NULL REFERENCES halls(hall_id) ON DELETE RESTRICT,
    start_time TIMESTAMP NOT NULL,
    ticket_price NUMERIC(8, 2) NOT NULL CHECK (ticket_price >= 0),
    UNIQUE (hall_id, start_time)
);

CREATE TABLE tickets (
    ticket_id SERIAL PRIMARY KEY,
    screening_id INTEGER NOT NULL REFERENCES screenings(screening_id) ON DELETE CASCADE,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id) ON DELETE RESTRICT,
    seat_row INTEGER NOT NULL CHECK (seat_row > 0),
    seat_number INTEGER NOT NULL CHECK (seat_number > 0),
    price_paid NUMERIC(8, 2) NOT NULL CHECK (price_paid >= 0),
    purchased_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (screening_id, seat_row, seat_number)
);

CREATE INDEX idx_screenings_movie_id ON screenings(movie_id);
CREATE INDEX idx_screenings_hall_id ON screenings(hall_id);
CREATE INDEX idx_screenings_start_time ON screenings(start_time);
CREATE INDEX idx_tickets_screening_id ON tickets(screening_id);
CREATE INDEX idx_tickets_customer_id ON tickets(customer_id);
CREATE INDEX idx_movie_genres_genre_id ON movie_genres(genre_id);
