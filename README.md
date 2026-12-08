# Интерактивный симулятор Машины Тьюринга

Курсовая работа по дисциплине «Теория алгоритмов».

- **Тема:** Реализация алгоритма на Машине Тьюринга
- **Автор:** Суворов Иван Андреевич (группа Б.ПИН.РИС-24.06)

## Описание

Программный комплекс моделирует работу детерминированной одноленточной Машины Тьюринга $M = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ с двусторонней бесконечной лентой и объединяет основные технологии курса:

- **ООП и модель предметной области:** абстрактный базовый класс `AbstractAutomaton(ABC)`, свойства (`@property`), перегрузка dunder-методов (`__len__`, `__str__`, `__repr__`, `__eq__`, `__getitem__`, `__iter__`), иерархия исключений (`TuringError`);
- **Ленивые вычисления и параллелизм:** генератор тактов `trace_generator()` (`yield`), `filter()` при поиске меток, параллельный замер временной сложности через `ProcessPoolExecutor`;
- **Графический интерфейс на PySide6 и Qt Designer:** скомпилированная форма `main_window.ui` → `ui_mainwindow.py`, спокойная светлая QSS-тема, плавная анимация движения головки на базе `QPropertyAnimation` (`OutCubic`), редактор переходов $\delta(q, s)$ и график $T(n)$ в Matplotlib;
- **Веб-интерфейс и REST API на FastAPI:** сервер `uvicorn` (`python -m turing_sim.web_main`), интерактивная лента и таблица переходов в браузере (`/web/`), график $T(n)$ на Chart.js, OpenAPI-документация (`/docs`) и работа с той же БД;
- **База данных и Docker:** хранение пользовательских меток (`saved_bookmarks`) и журнала событий (`activity_logs`) в **PostgreSQL 17** внутри Docker-контейнера (порт `5434`) с автоматическим локальным резервом на **SQLite**.

### Встроенные классические алгоритмы

1. **Унарный инкремент (+1)** — `111` → `1111` ($O(n)$)
2. **Унарное сложение (a + b)** — `111+11` → `11111` ($O(a + b)$)
3. **Побитовая инверсия ($\neg x$)** — `1011001` → `0100110` ($O(n)$)
4. **Проверка палиндрома (Y / N)** — `10101` → `Y`, `1011` → `N` ($O(n^2)$)
5. **Унарное умножение (a * b)** — `111*11` → `111*11=111111` ($O(a \cdot (a + b) \cdot b)$)

## Структура проекта

```text
turing_machine_simulator/
├── turing_sim/
│   ├── main.py                      # Точка входа GUI (PySide6)
│   ├── web_main.py                  # Точка входа веб-сервера (FastAPI + Uvicorn)
│   ├── cli.py                       # Консольный режим и команды БД
│   ├── core/
│   │   ├── base.py                  # Абстрактный автомат AbstractAutomaton(ABC)
│   │   ├── exceptions.py            # Собственные исключения
│   │   ├── tape.py                  # Двусторонняя бесконечная лента
│   │   ├── rules.py                 # Таблица переходов δ(q, s) и JSON-сериализация
│   │   ├── machine.py               # Движок, trace_generator() и step_back()
│   │   └── presets.py               # 5 классических алгоритмов и ProcessPoolExecutor
│   ├── database/
│   │   ├── connection.py            # PostgreSQL (Docker) + SQLite fallback
│   │   ├── schema.py                # DDL-таблицы и стартовое наполнение
│   │   └── repositories.py          # BookmarkRepository (вкл. delete_last) и ActivityLogRepository
│   ├── api/
│   │   ├── schemas.py               # Pydantic-схемы REST API
│   │   └── main.py                  # FastAPI-приложение и маршруты /api/*
│   ├── web/
│   │   ├── index.html               # Одностраничный веб-интерфейс (3 вкладки)
│   │   ├── style.css                # Светлая палитра веб-интерфейса
│   │   ├── app.js                   # Интерактивная логика ленты, БД и Chart.js
│   │   └── vendor/                  # Локальная библиотека Chart.js
│   └── gui/
│       ├── main_window.ui           # Визуальная форма Qt Designer
│       ├── ui_mainwindow.py         # Скомпилированный UI (pyside6-uic)
│       ├── styles.py                # Светлая таблица стилей QSS
│       ├── tape_widget.py           # Отрисовка ленты + QPropertyAnimation
│       ├── simulator_controller.py  # Контроллер вкладки симулятора
│       ├── trace_controller.py      # Контроллер трассировки и графиков T(n)
│       ├── database_controller.py   # Контроллер меток и журнала действий
│       └── main_window.py           # Главное окно и меню
├── examples/                        # Внешние JSON-примеры (в т.ч. проверка скобок)
├── tests/                           # Модульные и интеграционные тесты (pytest)
├── Dockerfile                       # Образ CLI и веб-сервера
├── compose.yaml                     # PostgreSQL 17 (порт 5434) + web + CLI
└── .env.example                     # Параметры подключения к БД
```

## Инструкции по запуску

### 1. Подготовка окружения и запуск с локальной SQLite

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Повторная генерация Python-кода из формы Qt Designer (при изменении .ui)
pyside6-uic turing_sim/gui/main_window.ui -o turing_sim/gui/ui_mainwindow.py

# Запуск графического интерфейса (PySide6)
python -m turing_sim.main

# Запуск веб-интерфейса (http://127.0.0.1:8000/web/ и /docs)
python -m turing_sim.web_main
```

### 2. Запуск PostgreSQL и веб-сервиса в Docker

```bash
# Поднять PostgreSQL 17 и веб-интерфейс в фоне
docker compose up -d db web

# Запустить GUI с подключением к PostgreSQL в Docker
TURING_DATABASE_URL="postgresql://turing_user:turing_pass@127.0.0.1:5434/turing_sim" \
  python -m turing_sim.main

# Либо выполнить команды CLI внутри контейнера app
docker compose --profile cli run --rm app bookmarks --seed
docker compose --profile cli run --rm app save-bookmark --label "Умножение 3x2" --algo unary_multiplication --input "111*11"
docker compose --profile cli run --rm app logs
docker compose --profile cli run --rm app delete-last
```

### 3. Консольный режим и автотесты

```bash
python -m turing_sim.cli list
python -m turing_sim.cli run --algo unary_multiplication --input "111*11" --trace
python -m turing_sim.cli bench --algo all --parallel

# Автоматическое тестирование
QT_QPA_PLATFORM=offscreen python -m pytest -v
```
