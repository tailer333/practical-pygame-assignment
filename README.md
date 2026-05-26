# Сбор монет — практическое задание PyGame

Простая 2D-аркада на PyGame с таблицей рекордов в SQLite3. Интерфейс и подсказки на русском языке.

## Требования

- Python 3.10+
- Windows / Linux / macOS

## Установка и запуск

```bash
cd practical-pygame-assignment
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/macOS
pip install -r requirements.txt
python main.py
```

## Управление

| Действие | Клавиши |
|----------|---------|
| Движение | Стрелки ← ↑ → ↓ |
| Старт из меню | Enter или Пробел |
| Подтвердить ник | Enter |
| После игры: повтор | R |
| После игры: меню | M |
| Выход | Esc (на экране окончания) |

## Правила

1. Перед игрой введите **никнейм**.
2. Собирайте **золотые монеты** (+10 очков за монету).
3. Соберите **12 монет** — откроется **зелёный выход**; дойдите до него, чтобы **победить**.
4. Избегайте **красных врагов** (3 жизни; после удара краткая неуязвимость).
5. **Проигрыш**: здоровье = 0 или истекло **75 секунд**.
6. В конце партии показывается ваш счёт и **топ-5** игроков из базы SQLite.

## Структура проекта

| Файл | Назначение |
|------|------------|
| `main.py` | Игровой цикл, состояния (меню, ввод имени, игра, конец) |
| `player.py` | Класс `Player` — персонаж, движение, здоровье |
| `database.py` | Класс `Leaderboard` — SQLite, сохранение и топ-5 |
| `scores.db` | Создаётся автоматически при первом запуске |
| `requirements.txt` | Зависимости (`pygame`) |

## ООП и база данных

- **`Player`** (`player.py`) — спрайт игрока, движение стрелками, столкновения, HP.
- **`Leaderboard`** (`database.py`) — `save_score(name, score)`, `get_top5()`.

Таблица `players`:

```sql
CREATE TABLE players (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    score INTEGER NOT NULL,
    played_at TEXT NOT NULL
);
```

## Публикация на GitHub

Если репозиторий ещё не создан:

```bash
git init
git add .
git commit -m "Практическое задание: PyGame и SQLite топ-5"
gh repo create practical-pygame-assignment --public --source=. --remote=origin --push
```

Без GitHub CLI: создайте пустой репозиторий на [github.com](https://github.com/new), затем:

```bash
git remote add origin https://github.com/ВАШ_ЛОГИН/practical-pygame-assignment.git
git branch -M main
git push -u origin main
```

## Лицензия

Учебный проект — свободное использование в рамках задания.
