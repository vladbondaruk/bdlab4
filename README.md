# Лабораторна робота 4. База даних кінотеатру

PostgreSQL (Supabase, схема `cinema`) + консольний застосунок на Python.

- `database/` — SQL-скрипти (структура, дані, запити)
- `console_app/` — консольний CRUD-застосунок
- `docs/` — ER-діаграма та звіт

Запуск застосунку:

```bash
cd console_app
pip install -r requirements.txt
export DATABASE_URL="postgresql://..."   # Windows PowerShell: $env:DATABASE_URL="postgresql://..."
python main.py
```
