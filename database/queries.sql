SET search_path TO cinema;

-- Запит 1 (проста вибірка): фільми після 2000 року за тривалістю
SELECT title, release_year, duration_min, age_rating
FROM movies
WHERE release_year >= 2000
ORDER BY duration_min DESC;

-- Запит 2 (JOIN): розклад сеансів
SELECT s.screening_id, m.title, h.name AS hall, h.hall_type, s.start_time, s.ticket_price
FROM screenings s
INNER JOIN movies m ON s.movie_id = m.movie_id
INNER JOIN halls h ON s.hall_id = h.hall_id
ORDER BY s.start_time;

-- Запит 3 (агрегація): продані квитки та виручка за фільмами
SELECT m.title,
       COUNT(t.ticket_id) AS tickets_sold,
       COALESCE(SUM(t.price_paid), 0) AS revenue
FROM movies m
LEFT JOIN screenings s ON s.movie_id = m.movie_id
LEFT JOIN tickets t ON t.screening_id = s.screening_id
GROUP BY m.movie_id, m.title
ORDER BY revenue DESC, m.title;

-- Запит 4 (підзапит): квитки дорожчі за середню ціну
SELECT c.first_name, c.last_name, m.title, t.price_paid
FROM tickets t
INNER JOIN customers c ON t.customer_id = c.customer_id
INNER JOIN screenings s ON t.screening_id = s.screening_id
INNER JOIN movies m ON s.movie_id = m.movie_id
WHERE t.price_paid > (SELECT AVG(price_paid) FROM tickets)
ORDER BY t.price_paid DESC, c.last_name;

-- Запит 5 (складний): фільми з жанрами та кількістю сеансів
SELECT m.title,
       STRING_AGG(DISTINCT g.name, ', ') AS genres,
       COUNT(DISTINCT s.screening_id) AS screenings_count
FROM movies m
INNER JOIN movie_genres mg ON mg.movie_id = m.movie_id
INNER JOIN genres g ON g.genre_id = mg.genre_id
LEFT JOIN screenings s ON s.movie_id = m.movie_id
GROUP BY m.movie_id, m.title
ORDER BY screenings_count DESC, m.title;
