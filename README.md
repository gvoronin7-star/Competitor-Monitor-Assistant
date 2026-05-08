# 🔍 Мониторинг конкурентов - AI Ассистент

**Версия:** 2.0.0  
**Статус:** ✅ Стабильная версия  
**Последнее обновление:** 2025-05-08

MVP приложение для анализа конкурентной среды с поддержкой мультимодальности (текст и изображения).

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-purple.svg)
![Tests](https://img.shields.io/badge/Tests-100%25-success.svg)
![Coverage](https://img.shields.io/badge/Coverage-83%25-success.svg)

## 📸 Демонстрация

![Демонстрация работы ассистента](2026-05-08_12-37-26.png)

## 📋 Описание

Приложение позволяет:
- **Анализировать текст конкурентов** — получать структурированную аналитику с сильными/слабыми сторонами, уникальными предложениями и рекомендациями
- **Анализировать изображения** — баннеры, скриншоты сайтов, упаковки товаров с оценкой визуального стиля
- **Парсить сайты** — автоматически извлекать и анализировать контент по URL
- **Хранить историю** — последние 10 запросов сохраняются для быстрого доступа
- **API документация** — интерактивный Swagger UI и ReDoc

## 🚀 Быстрый старт

### 1. Клонирование и установка зависимостей

```bash
# Клонируйте репозиторий
cd pem08

# Создайте виртуальное окружение
python -m venv venv

# Активируйте окружение
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Установите зависимости
pip install -r requirements.txt
```

### 2. Настройка переменных окружения

Создайте файл `.env` в корне проекта (используйте `env.example.txt` как шаблон):

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
OPENAI_VISION_MODEL=gpt-4o-mini
API_HOST=0.0.0.0
API_PORT=8000
HISTORY_FILE=history.json
HISTORY_LIMIT=10
PARSER_TIMEOUT=10
```

### 3. Запуск приложения

```bash
# Вариант 1: через uvicorn
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

# Вариант 2: через run.py
python run.py
```

Приложение будет доступно по адресу: http://localhost:8000

## 📁 Структура проекта

```
pem08/
├── backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI приложение (168 строк)
│   ├── config.py            # Конфигурация (32 строки, 100% покрытие)
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py       # Pydantic модели (36 строк, 100% покрытие)
│   └── services/
│       ├── __init__.py
│       ├── openai_service.py    # Работа с OpenAI API (153 строки, 99% покрытие)
│       ├── parser_service.py    # Парсинг веб-страниц (144 строки, 56% покрытие)
│       └── history_service.py   # Управление историей (73 строки, 88% покрытие)
├── frontend/
│   ├── index.html           # HTML страница
│   ├── styles.css           # Стили
│   └── app.js               # JavaScript логика
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # Тестовые фикстуры
│   ├── test_schemas.py      # Тесты схем (24 теста, 100% покрытие)
│   ├── test_config.py       # Тесты конфигурации (11 тестов, 100% покрытие)
│   ├── test_openai_service.py    # Тесты OpenAI (11 тестов, 92% покрытие)
│   ├── test_parser_service.py    # Тесты парсера (14 тестов, 56% покрытие)
│   ├── test_history_service.py   # Тесты истории (9 тестов, 88% покрытие)
│   ├── test_api.py          # Интеграционные тесты (16 тестов)
│   └── test_main.py         # Тесты middleware (11 тестов)
├── .github/
│   └── workflows/
│       └── test.yml         # CI/CD пайплайн
├── .pre-commit-config.yaml  # Pre-commit хуки
├── pytest.ini               # Конфигурация pytest
├── requirements.txt         # Основные зависимости
├── requirements-test.txt    # Зависимости для тестирования
├── run.py                   # Скрипт запуска
├── run_tests.py             # Скрипт запуска тестов
├── env.example.txt          # Пример .env файла
├── history.json             # Файл истории
├── docs.md                  # Подробная документация API
├── TESTING.md               # Руководство по тестированию
├── FINAL_REPORT.md          # Финальный отчёт
├── RESULTS.md               # Сводка результатов
└── README.md                # Этот файл
```

## 🔧 Функциональность

### Анализ текста (`POST /analyze_text`)
- **Минимум:** 10 символов
- **Максимум:** зависит от лимитов модели
- **Ответ:**
  ```json
  {
    "success": true,
    "analysis": {
      "strengths": ["Сильная сторона 1", "Сильная сторона 2"],
      "weaknesses": ["Слабая сторона 1"],
      "unique_offers": ["УТП 1"],
      "recommendations": ["Рекомендация 1"],
      "summary": "Общее резюме"
    }
  }
  ```

### Анализ изображений (`POST /analyze_image`)
- **Форматы:** PNG, JPG, JPEG, GIF, WEBP
- **Ответ:**
  ```json
  {
    "success": true,
    "analysis": {
      "description": "Описание изображения",
      "marketing_insights": ["Инсайт 1"],
      "visual_style_score": 7,
      "visual_style_analysis": "Анализ стиля",
      "recommendations": ["Рекомендация 1"]
    }
  }
  ```

### Парсинг сайтов (`POST /parse_demo`)
- **Требуется:** Chrome/Chromium установлен
- **Извлекает:** title, h1, первый абзац
- **Анализирует:** автоматически через OpenAI

### История запросов
- **GET /history** — получить последние 10 запросов
- **DELETE /history** — очистить историю
- **Хранение:** JSON файл в корне проекта

## 🧪 Тестирование

Проект полностью покрыт тестами (96 тестов, 100% успешность):

```bash
# Все тесты
pytest

# Параллельное выполнение (быстрее!)
pytest -n auto

# С покрытием
pytest --cov=backend --cov-report=term-missing

# С HTML отчётом
pytest --cov=backend --cov-report=html
start htmlcov\index.html

# Только unit тесты
pytest tests/test_schemas.py tests/test_config.py tests/test_openai_service.py

# Интеграционные тесты
pytest tests/test_api.py tests/test_main.py
```

### Текущая статистика тестов:
- **Всего тестов:** 96
- **Пройдено:** 96 (100%)
- **Покрытие кода:** 83%
- **Время выполнения:** ~54 сек

## 🛠️ Технологии

### Backend
- **Python** 3.11+
- **FastAPI** 0.104+ — современный веб-фреймворк
- **Pydantic** — валидация данных
- **httpx** — HTTP клиент
- **BeautifulSoup4** — парсинг HTML
- **Selenium** — автоматизация браузера

### AI/ML
- **OpenAI API** — GPT-4o-mini для анализа
- **Мультимодальность** — текст + изображения

### Frontend
- **Vanilla JavaScript** — без фреймворков
- **CSS3** — современные стили
- **Fetch API** — асинхронные запросы

### Тестирование
- **pytest** — фреймворк для тестов
- **pytest-asyncio** — асинхронные тесты
- **pytest-cov** — покрытие кода
- **pytest-xdist** — параллельное выполнение
- **Hypothesis** — property-based тестирование
- **httpx** — тестирование API
- **Mock/MagicMock** — мокирование

### DevOps
- **pre-commit** — хуки перед коммитом
- **GitHub Actions** — CI/CD
- **black** — форматирование кода
- **flake8** — линтинг
- **isort** — сортировка импортов

## 📖 API Документация

После запуска сервера доступна интерактивная документация:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

Подробная документация API:
- [docs.md](docs.md) — полная документация
- [TESTING.md](TESTING.md) — руководство по тестированию

## 📊 Метрики проекта

| Метрика | Значение |
|---------|----------|
| **Всего строк кода** | ~610 (backend) |
| **Всего тестов** | 96 |
| **Успешность тестов** | 100% |
| **Покрытие кода** | 83% |
| **Время тестов** | ~54 сек |
| **Версия Python** | 3.11+ |
| **Версия FastAPI** | 0.104+ |

## 🎯 Приоритеты разработки

### Sprint 1 (Неделя 1)
- [x] ✅ Исправить все неудачные тесты
- [x] ✅ Увеличить покрытие critical модулей
- [ ] ⏳ Уменьшить warnings до <1000
- [ ] ⏳ Включить параллельное выполнение по умолчанию

### Sprint 2 (Неделя 2-3)
- [ ] ⏳ Увеличить покрытие parser_service до 80%
- [ ] ⏳ Переписать property-based тесты с мокированием
- [ ] ⏳ Добавить E2E тесты для desktop модуля

### Sprint 3 (Неделя 4)
- [ ] ⏳ Достичь 90% общего покрытия
- [ ] ⏳ Настроить Codecov интеграцию
- [ ] ⏳ Добавить тесты для новых фич

## ⚠️ Требования

### Обязательные
- Python 3.11+
- OpenAI API ключ с доступом к GPT-4o-mini
- Интернет-соединение для работы AI

### Опциональные (для парсинга сайтов)
- Chrome/Chromium браузер
- ChromeDriver

## 📝 Дополнительные ресурсы

- [**Документация API**](docs.md) — подробная документация всех эндпоинтов
- [**Руководство по тестированию**](TESTING.md) — как запускать и писать тесты
- [**История изменений**](CHANGELOG.md) — полная история версий проекта

## 🤝 Вклад

Вклад приветствуется! Пожалуйста, прочитайте руководство по вкладу перед началом работы.

1. Fork проект
2. Создайте ветку для фичи (`git checkout -b feature/amazing-feature`)
3. Commit изменений (`git commit -m 'Add amazing feature'`)
4. Push в ветку (`git push origin feature/amazing-feature`)
5. Откройте Pull Request

## 📄 Лицензия

MIT License. См. файл [LICENSE](LICENSE) для подробностей.

---

**Разработано с ❤️ командой NLP-Core-Team**  
**Версия:** 2.0.0  
**Дата последнего обновления:** 2025-05-08

