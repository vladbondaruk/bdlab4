from database import DatabaseConnection

AGE_RATINGS = ('0+', '6+', '12+', '16+', '18+')


def get_all_movies(db):
    cursor = db.execute_query("""
        SELECT movie_id, title, release_year, duration_min, age_rating, country
        FROM movies
        ORDER BY movie_id
    """)
    return cursor.fetchall() if cursor else []


def add_movie(db, title, year, duration, age_rating, country):
    cursor = db.execute_query("""
        INSERT INTO movies (title, release_year, duration_min, age_rating, country)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING movie_id
    """, (title, year, duration, age_rating, country))
    if cursor:
        print(f"Фільм додано з ID: {cursor.fetchone()[0]}")


def update_movie(db, movie_id, title, duration):
    cursor = db.execute_query(
        "UPDATE movies SET title = %s, duration_min = %s WHERE movie_id = %s",
        (title, duration, movie_id))
    if cursor:
        if cursor.rowcount:
            print(f"Фільм ID {movie_id} оновлено")
        else:
            print("Фільм з таким ID не знайдено")


def delete_movie(db, movie_id):
    cursor = db.execute_query("DELETE FROM movies WHERE movie_id = %s", (movie_id,))
    if cursor:
        if cursor.rowcount:
            print(f"Фільм ID {movie_id} видалено")
        else:
            print("Фільм з таким ID не знайдено")


def search_movies(db, term):
    cursor = db.execute_query("""
        SELECT movie_id, title, release_year, duration_min, age_rating, country
        FROM movies
        WHERE LOWER(title) LIKE LOWER(%s)
        ORDER BY title
    """, (f"%{term}%",))
    return cursor.fetchall() if cursor else []


def get_schedule(db):
    cursor = db.execute_query("""
        SELECT s.screening_id, m.title, h.name, s.start_time, s.ticket_price
        FROM screenings s
        INNER JOIN movies m ON s.movie_id = m.movie_id
        INNER JOIN halls h ON s.hall_id = h.hall_id
        ORDER BY s.start_time
    """)
    return cursor.fetchall() if cursor else []


def get_revenue(db):
    cursor = db.execute_query("""
        SELECT m.title, COUNT(t.ticket_id), COALESCE(SUM(t.price_paid), 0)
        FROM movies m
        LEFT JOIN screenings s ON s.movie_id = m.movie_id
        LEFT JOIN tickets t ON t.screening_id = s.screening_id
        GROUP BY m.movie_id, m.title
        ORDER BY 3 DESC, m.title
    """)
    return cursor.fetchall() if cursor else []


def display_movies(movies):
    if not movies:
        print("Фільми не знайдено")
        return
    print("\n" + "-" * 95)
    print(f"{'ID':<4} {'Назва':<36} {'Рік':<6} {'Хв.':<5} {'Вік':<5} {'Країна':<20}")
    print("-" * 95)
    for m in movies:
        print(f"{m[0]:<4} {m[1]:<36} {m[2]:<6} {m[3]:<5} {m[4]:<5} {m[5] or '':<20}")
    print("-" * 95)


def display_schedule(rows):
    if not rows:
        print("Сеансів не знайдено")
        return
    print("\n" + "-" * 90)
    print(f"{'ID':<4} {'Фільм':<36} {'Зал':<10} {'Початок':<18} {'Ціна':<8}")
    print("-" * 90)
    for r in rows:
        print(f"{r[0]:<4} {r[1]:<36} {r[2]:<10} {r[3].strftime('%Y-%m-%d %H:%M'):<18} {r[4]:<8}")
    print("-" * 90)


def display_revenue(rows):
    print("\n" + "-" * 70)
    print(f"{'Фільм':<40} {'Квитків':<10} {'Виручка, грн':<15}")
    print("-" * 70)
    for r in rows:
        print(f"{r[0]:<40} {r[1]:<10} {r[2]:<15}")
    print("-" * 70)


def ask_int(prompt):
    try:
        return int(input(prompt))
    except ValueError:
        print("Потрібно ввести ціле число")
        return None


def main_menu():
    print("\n" + "=" * 50)
    print("СИСТЕМА УПРАВЛІННЯ КІНОТЕАТРОМ")
    print("=" * 50)
    print("1. Переглянути всі фільми")
    print("2. Додати фільм")
    print("3. Оновити фільм")
    print("4. Видалити фільм")
    print("5. Пошук фільмів за назвою")
    print("6. Розклад сеансів")
    print("7. Виручка за фільмами")
    print("0. Вихід")
    print("=" * 50)
    return input("Оберіть опцію: ")


def main():
    db = DatabaseConnection()
    db.connect()
    if not db.conn:
        print("Не вдалося підключитися до бази даних")
        return

    while True:
        choice = main_menu()

        if choice == '1':
            display_movies(get_all_movies(db))

        elif choice == '2':
            print("\n--- Додавання фільму ---")
            title = input("Назва: ")
            year = ask_int("Рік випуску: ")
            duration = ask_int("Тривалість (хв): ")
            rating = input(f"Віковий рейтинг {AGE_RATINGS}: ")
            country = input("Країна: ")
            if year is not None and duration is not None:
                add_movie(db, title, year, duration, rating, country)

        elif choice == '3':
            display_movies(get_all_movies(db))
            movie_id = ask_int("\nID фільму для оновлення: ")
            title = input("Нова назва: ")
            duration = ask_int("Нова тривалість (хв): ")
            if movie_id is not None and duration is not None:
                update_movie(db, movie_id, title, duration)

        elif choice == '4':
            display_movies(get_all_movies(db))
            movie_id = ask_int("\nID фільму для видалення: ")
            if movie_id is not None:
                confirm = input(f"Видалити фільм ID {movie_id}? (так/ні): ")
                if confirm.lower() == 'так':
                    delete_movie(db, movie_id)

        elif choice == '5':
            display_movies(search_movies(db, input("\nВведіть частину назви: ")))

        elif choice == '6':
            display_schedule(get_schedule(db))

        elif choice == '7':
            display_revenue(get_revenue(db))

        elif choice == '0':
            print("\nДо побачення!")
            break

        else:
            print("\nНевірна опція, спробуйте ще раз.")

        input("\nНатисніть Enter для продовження...")

    db.disconnect()


if __name__ == "__main__":
    main()
