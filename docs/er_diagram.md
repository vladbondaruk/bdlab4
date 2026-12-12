```mermaid
erDiagram
    MOVIES ||--o{ MOVIE_GENRES : "має"
    GENRES ||--o{ MOVIE_GENRES : "класифікує"
    MOVIES ||--o{ SCREENINGS : "демонструється на"
    HALLS ||--o{ SCREENINGS : "приймає"
    SCREENINGS ||--o{ TICKETS : "має"
    CUSTOMERS ||--o{ TICKETS : "купує"

    MOVIES {
        int movie_id PK
        varchar title
        int release_year
        int duration_min
        varchar age_rating
        varchar country
    }
    GENRES {
        int genre_id PK
        varchar name UK
    }
    MOVIE_GENRES {
        int movie_id PK,FK
        int genre_id PK,FK
    }
    HALLS {
        int hall_id PK
        varchar name UK
        varchar hall_type
        int rows_count
        int seats_per_row
    }
    SCREENINGS {
        int screening_id PK
        int movie_id FK
        int hall_id FK
        timestamp start_time
        numeric ticket_price
    }
    CUSTOMERS {
        int customer_id PK
        varchar first_name
        varchar last_name
        varchar email UK
        varchar phone
    }
    TICKETS {
        int ticket_id PK
        int screening_id FK
        int customer_id FK
        int seat_row
        int seat_number
        numeric price_paid
    }
```
