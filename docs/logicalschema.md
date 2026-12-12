# Логічна схема бази даних кінотеатру

СУБД: PostgreSQL (Supabase), схема `cinema`.

## Відношення

| Таблиця | Первинний ключ | Зовнішні ключі | Унікальність |
|---------|----------------|----------------|--------------|
| `genres` (genre_id, name) | genre_id | — | name |
| `movies` (movie_id, title, release_year, duration_min, age_rating, country, created_at) | movie_id | — | — |
| `movie_genres` (movie_id, genre_id) | (movie_id, genre_id) | movie_id → movies, genre_id → genres | складений PK |
| `halls` (hall_id, name, hall_type, rows_count, seats_per_row) | hall_id | — | name |
| `customers` (customer_id, first_name, last_name, email, phone, registered_at) | customer_id | — | email |
| `screenings` (screening_id, movie_id, hall_id, start_time, ticket_price) | screening_id | movie_id → movies, hall_id → halls | (hall_id, start_time) |
| `tickets` (ticket_id, screening_id, customer_id, seat_row, seat_number, price_paid, purchased_at) | ticket_id | screening_id → screenings, customer_id → customers | (screening_id, seat_row, seat_number) |

## Зв'язки

- `movies` — `genres`: багато-до-багатьох через `movie_genres`.
- `movies` — `screenings`: один-до-багатьох.
- `halls` — `screenings`: один-до-багатьох.
- `screenings` — `tickets`: один-до-багатьох.
- `customers` — `tickets`: один-до-багатьох.

## Правила видалення

- `ON DELETE RESTRICT`: фільм, зал або клієнт, на які є посилання, видалити не можна; жанр, який використовується у фільмах, теж.
- `ON DELETE CASCADE`: при видаленні фільму автоматично видаляються його рядки в `movie_genres`, а при видаленні сеансу — його квитки.

## Перевірка третьої нормальної форми

- **1НФ.** Усі атрибути атомарні. Жанри не зберігаються списком у полі `movies`, а винесені в окрему таблицю `genres` і зв'язок `movie_genres`.
- **2НФ.** Єдина таблиця зі складеним ключем — `movie_genres`, вона не має неключових атрибутів. В усіх інших таблицях ключ простий (`SERIAL`), тому часткових залежностей немає.
- **3НФ.** Транзитивних залежностей немає:
  - дані про фільм (назва, тривалість, рейтинг) зберігаються лише в `movies`, а `screenings` посилається на фільм через `movie_id`;
  - характеристики залу (тип, кількість рядів і місць) зберігаються лише в `halls`;
  - дані клієнта зберігаються лише в `customers`;
  - місткість залу не зберігається окремим полем, бо обчислюється як `rows_count * seats_per_row`.
- Поле `tickets.price_paid` не дублює `screenings.ticket_price`: це фактична ціна на момент продажу (наприклад, зі знижкою), яку не можна вивести зі стандартної ціни сеансу.

## Обмеження цілісності

- `CHECK` на роки, тривалість, вікові рейтинги (`'0+'`–`'18+'`), типи залів (`2D`, `3D`, `IMAX`, `VIP`), кількість рядів і місць, ціни, номери рядів і місць.
- `UNIQUE (hall_id, start_time)` забороняє два сеанси в одному залі одночасно.
- `UNIQUE (screening_id, seat_row, seat_number)` забороняє продати одне місце двічі.
- Індекси створено на зовнішніх ключах і на `screenings.start_time`.
