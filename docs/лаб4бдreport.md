# Звіт з лабораторної роботи №4

## Загальна інформація

- **ПІБ студента:** Бондарук Владислав Анатолійович
- **Група:** ІПЗ-31
- **Варіант (предметна область):** База даних кінотеатру
- **Рівень виконання:** 1 (самооцінка: 3, «задовільно»)
- **Репозиторій:** https://github.com/vladbondaruk/bdlab4

## Опис предметної області

Кінотеатр показує фільми в кількох залах різного типу (2D, 3D, IMAX, VIP). Кожен фільм має назву, рік випуску, тривалість, віковий рейтинг, країну та один або кілька жанрів. Фільми демонструються на сеансах: сеанс прив'язаний до фільму, залу, часу початку й ціни квитка. Клієнти купують квитки на конкретні місця (ряд і номер) на сеанс.

Система має підтримувати такі операції:

- ведення довідників фільмів, жанрів, залів і клієнтів;
- складання розкладу сеансів без накладок у залі;
- облік проданих квитків без подвійного продажу місць;
- звіти: розклад, виручка за фільмами, перелік дорогих квитків, жанри та кількість сеансів фільмів.

## Концептуальна модель

Модель містить 7 сутностей: Фільм (`movies`), Жанр (`genres`), Зал (`halls`), Клієнт (`customers`), Сеанс (`screenings`), Квиток (`tickets`) та асоціативну сутність `movie_genres` для зв'язку «багато-до-багатьох» між фільмами й жанрами.

Зв'язки:

- фільм має багато жанрів, жанр належить багатьом фільмам (M:N);
- фільм демонструється на багатьох сеансах (1:N);
- зал приймає багато сеансів (1:N);
- сеанс має багато квитків (1:N);
- клієнт купує багато квитків (1:N).

Код діаграми (Mermaid) лежить у файлі `docs/er_diagram.md`.

![ER-діаграма](https://github.com/user-attachments/assets/9582507d-9549-435c-9386-0d6689860594)

## Логічна схема

Опис таблиць, ключів, правил видалення та перевірку 3НФ винесено в файл [logical_schema.md](logical_schema.md). Коротко:

- усі таблиці мають сурогатний первинний ключ `SERIAL`, крім `movie_genres`, де ключ складений;
- таблиця `movie_genres` усуває повторювані групи (жанри не зберігаються списком у полі);
- характеристики фільму, залу й клієнта зберігаються в окремих таблицях, транзитивних залежностей немає, тому схема відповідає третій нормальній формі.

## Реалізація в PostgreSQL

Скрипт `database/01_create_tables.sql` створює схему `cinema` і 7 таблиць із обмеженнями `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`, `NOT NULL`, `CHECK` та індексами.

```sql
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
```

Особливості:

- `ON DELETE RESTRICT` захищає від видалення фільмів, залів і клієнтів, на які є посилання;
- `ON DELETE CASCADE` прибирає зв'язки фільм-жанр і квитки разом із батьківським записом;
- `UNIQUE (hall_id, start_time)` і `UNIQUE (screening_id, seat_row, seat_number)` не дозволяють накладки сеансів і подвійний продаж місць.

**Результат виконання скрипту:**

![Створення таблиць](https://github.com/user-attachments/assets/2e501242-5c5f-4831-a7df-8d3345acfe47)

### Тестові дані

Скрипт `database/02_insert_data.sql` додає по 10 і більше записів у кожну таблицю: 10 жанрів, 12 фільмів, 22 зв'язки фільм-жанр, 10 залів, 12 клієнтів, 14 сеансів, 20 квитків. Дані охоплюють різні віки, країни, типи залів і ціни (зокрема квиток зі знижкою 225 грн замість 250 грн).

Завершальний запит скрипту показує кількість рядків у кожній таблиці:

![Кількість записів](https://github.com/user-attachments/assets/523a3944-3cec-4b13-8a40-946d6f1b30d6)

## Налаштування Docker

Docker у цій роботі не використовувався. Базу даних PostgreSQL розгорнуто в хмарному сервісі Supabase (проєкт `lab`), скрипти виконувалися через SQL Editor. Усі об'єкти створено в окремій схемі `cinema`, щоб не змішувати їх із таблицями інших лабораторних робіт. Скрипти з папки `database/` самодостатні й за потреби можуть бути виконані в контейнері PostgreSQL.

## SQL-запити

Усі запити лежать у файлі `database/queries.sql`.

### Запит 1. Проста вибірка з фільтрацією та сортуванням

Фільми, випущені після 2000 року, від найдовшого до найкоротшого.

```sql
SELECT title, release_year, duration_min, age_rating
FROM movies
WHERE release_year >= 2000
ORDER BY duration_min DESC;
```

Результат: 8 фільмів, першим іде «Опенгеймер» (180 хв), останнім — «Внутрішньоголов 2» (96 хв).

![Запит 1](https://github.com/user-attachments/assets/53349954-4bc8-415d-ad73-d62fc6676dbe)

### Запит 2. З'єднання таблиць (JOIN)

Розклад сеансів із назвою фільму, залом, типом залу, часом і ціною.

```sql
SELECT s.screening_id, m.title, h.name AS hall, h.hall_type, s.start_time, s.ticket_price
FROM screenings s
INNER JOIN movies m ON s.movie_id = m.movie_id
INNER JOIN halls h ON s.hall_id = h.hall_id
ORDER BY s.start_time;
```

Результат: 14 сеансів від 11 до 15 грудня 2026 року, відсортовані за часом початку.

![Запит 2](https://github.com/user-attachments/assets/0fb9f927-1a1d-4752-8bc5-4da3ca2d3485)

### Запит 3. Агрегація

Кількість проданих квитків і виручка за кожним фільмом. `LEFT JOIN` залишає у списку фільми без продажів.

```sql
SELECT m.title,
       COUNT(t.ticket_id) AS tickets_sold,
       COALESCE(SUM(t.price_paid), 0) AS revenue
FROM movies m
LEFT JOIN screenings s ON s.movie_id = m.movie_id
LEFT JOIN tickets t ON t.screening_id = s.screening_id
GROUP BY m.movie_id, m.title
ORDER BY revenue DESC, m.title;
```

Результат: 12 рядків. Найбільша виручка в «Дюни: Частина друга» (5 квитків, 1270 грн), далі «Сяйво» (700 грн). «Крижане серце» не має продажів (0 квитків, 0 грн). Загалом продано 20 квитків на 4185 грн.

![Запит 3](https://github.com/user-attachments/assets/fabf8822-85c1-4fed-957a-0474a11955f8)

### Запит 4. Підзапит

Квитки, ціна яких перевищує середню ціну проданого квитка (середня становить 209,25 грн).

```sql
SELECT c.first_name, c.last_name, m.title, t.price_paid
FROM tickets t
INNER JOIN customers c ON t.customer_id = c.customer_id
INNER JOIN screenings s ON t.screening_id = s.screening_id
INNER JOIN movies m ON s.movie_id = m.movie_id
WHERE t.price_paid > (SELECT AVG(price_paid) FROM tickets)
ORDER BY t.price_paid DESC, c.last_name;
```

Результат: 11 квитків дорожчих за середню ціну, найдорожчі (350 грн) куплені на «Сяйво».

![Запит 4](https://github.com/user-attachments/assets/72e48e14-dc3f-4055-85ea-e2ef24429aa5)

### Запит 5. Складний запит із кількома JOIN та групуванням

Фільми з переліком жанрів в одному полі та кількістю сеансів.

```sql
SELECT m.title,
       STRING_AGG(DISTINCT g.name, ', ') AS genres,
       COUNT(DISTINCT s.screening_id) AS screenings_count
FROM movies m
INNER JOIN movie_genres mg ON mg.movie_id = m.movie_id
INNER JOIN genres g ON g.genre_id = mg.genre_id
LEFT JOIN screenings s ON s.movie_id = m.movie_id
GROUP BY m.movie_id, m.title
ORDER BY screenings_count DESC, m.title;
```

Результат: 12 фільмів. Два сеанси мають «Дюна: Частина друга» (Пригоди, Фантастика) і «Внутрішньоголов 2» (Анімація, Комедія), решта фільмів — по одному.

![Запит 5](https://github.com/user-attachments/assets/9c22db8b-faaa-4699-9559-9524371b1f33)

## Консольний застосунок

Застосунок написано мовою Python з бібліотекою `psycopg2`. Файли:

- `console_app/database.py` — клас `DatabaseConnection` (підключення, виконання запитів із відкатом при помилці);
- `console_app/main.py` — меню та CRUD-операції.

Рядок підключення береться зі змінної середовища `DATABASE_URL`, тому пароль не зберігається в коді. Усі запити параметризовані (`%s`), що захищає від SQL-ін'єкцій. Після підключення виконується `SET search_path TO cinema`.

**Підключення та перегляд фільмів (Read).** Застосунок успішно підключився до бази й вивів 12 фільмів.

![Перегляд фільмів](https://github.com/user-attachments/assets/8e200eb0-e93c-413a-9ad5-40f1dd9ff238)

**Додавання фільму (Create).** Додано тестовий фільм, програма повернула його ID.

![Додавання фільму](https://github.com/user-attachments/assets/034a25ca-8ad3-458a-8d99-4d1d9d6a7a0b)

**Оновлення фільму (Update).** Змінено назву й тривалість доданого фільму.

![Оновлення фільму](https://github.com/user-attachments/assets/f672209b-7227-4bd0-bfd5-b93c8cd07e4f)

**Пошук за назвою.** Пошук за частиною назви без урахування регістру.

![Пошук фільмів](https://github.com/user-attachments/assets/57d08c35-bbcd-4d40-bced-08d2179b2aa1)

**Видалення фільму (Delete).** Тестовий фільм видалено після підтвердження. Фільми, що мають сеанси, видалити не можна через `ON DELETE RESTRICT`, застосунок у такому випадку виводить повідомлення про помилку.

![Видалення фільму](https://github.com/user-attachments/assets/a77ee981-7fa3-4a54-8977-275799db2bc9)

## Висновки

У ході роботи пройдено повний цикл розробки бази даних: від аналізу предметної області до застосунку. Для кінотеатру спроєктовано ER-модель із 7 сутностей, зв'язок «багато-до-багатьох» між фільмами та жанрами розв'язано через проміжну таблицю, а схему приведено до третьої нормальної форми. Структуру реалізовано в PostgreSQL з обмеженнями цілісності (`PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`, `CHECK`) та індексами, а базу наповнено тестовими даними (10 і більше рядків у кожній таблиці). Написано 5 SQL-запитів різної складності (фільтрація, JOIN, агрегація, підзапит, групування з `STRING_AGG`) і консольний застосунок на Python з операціями CRUD та пошуком.

Здобуто навички проєктування нормалізованої схеми, застосування обмежень для захисту даних (зокрема від накладок сеансів і подвійного продажу місць) та підключення застосунку до бази через `psycopg2` з параметризованими запитами.

Труднощі: потрібно було використати окрему схему `cinema`, оскільки в проєкті Supabase уже були таблиці з інших лабораторних, і підібрати правильний рядок підключення (Session pooler), щоб застосунок на Fedora міг з'єднатися з базою; також довелося оновити версію `psycopg2-binary` під новий Python.
