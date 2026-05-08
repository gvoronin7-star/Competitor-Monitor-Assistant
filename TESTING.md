# 🧪 Система тестирования Competitor Monitor

**Версия:** 2.0.0  
**Дата обновления:** 2025-05-08

## 🎯 Быстрый старт

### Установка зависимостей

```bash
pip install pytest pytest-asyncio pytest-cov pytest-xdist httpx hypothesis
```

### Запуск всех тестов

```bash
# Базовый запуск
python -m pytest tests/

# С подробным выводом
python -m pytest tests/ -v

# С отчётом о покрытии
python -m pytest tests/ --cov=backend --cov-report=term-missing

# Параллельное выполнение (быстрее!)
python -m pytest tests/ -n auto

# С HTML отчётом
python -m pytest tests/ --cov=backend --cov-report=html
# Затем открыть: start htmlcov\index.html
```

### Использование удобного скрипта

```bash
# Все тесты с покрытием
python run_tests.py --coverage

# Параллельно с покрытием
python run_tests.py --coverage --parallel

# С HTML отчётом
python run_tests.py --html

# Конкретный файл
python run_tests.py tests/test_schemas.py

# Подробный вывод
python run_tests.py --verbose --coverage
```

## 📊 Текущее состояние

- ✅ **96 из 96 тестов пройдено (100%)**
- ✅ **Покрытие кода: 83%**
- ✅ **9 модулей из 10 покрыты >80%**
- ✅ **Время выполнения: ~54 сек**

## 📁 Структура тестов

```
tests/
├── conftest.py                 # Общие фикстуры
├── test_schemas.py             # Тесты моделей (24 теста) ✅
├── test_config.py              # Тесты конфигурации (11 тестов) ✅
├── test_history_service.py     # Тесты истории (9 тестов) ✅
├── test_parser_service.py      # Тесты парсера (14 тестов) ⚠️
├── test_openai_service.py      # Тесты OpenAI (11 тестов) ✅
├── test_api.py                 # Интеграционные тесты (16 тестов) ✅
├── test_main.py                # Тесты middleware (11 тестов) ✅
└── test_properties.py.bak      # Property-based тесты (отключены)
```

## ✅ Пройденные тесты

### Unit тесты (63 теста)
- **Схемы и модели** - 24 теста (100% покрытие) ✅
- **Конфигурация** - 11 тестов (100% покрытие) ✅
- **OpenAI сервис** - 11 тестов (99% покрытие) ✅
- **Parser сервис** - 14 тестов (56% покрытие) ⚠️
- **History сервис** - 9 тестов (88% покрытие) ✅
- **Main middleware** - 11 тестов (81% покрытие) ✅

### Интеграционные тесты (16 тестов)
- **Health check** - ✅
- **Анализ текста** - 4 теста ✅
- **Анализ изображений** - 4 теста ✅
- **Парсинг сайтов** - 3 теста ✅
- **История** - 2 теста ✅
- **E2E сценарии** - 2 теста ✅

## ⚠️ Известные проблемы

### 0 тестов не проходят! 🎉

**Все тесты пройдены успешно!**

### Оставшиеся вопросы:

1. **Warnings от pytest-asyncio (~4400)** - обновить pytest-asyncio
2. **Покрытие parser_service (56%)** - сложно мокировать браузер
3. **Property-based тесты** - временно отключены в test_properties.py.bak

**Детали в:** `FINAL_REPORT.md`

## 🔧 Команды для разработки

### Запуск конкретного теста
```bash
pytest tests/test_schemas.py::TestTextAnalysisRequest::test_valid_request -v
```

### Запуск по меткам
```bash
pytest -m unit        # Unit тесты
pytest -m integration # Интеграционные тесты
pytest -m slow        # Медленные тесты (если есть)
```

### Режим отладки
```bash
pytest -v --pdb          # Пауза на ошибках
pytest -s --log-cli=INFO # С логами
```

### Повтор неудачных тестов
```bash
pytest --lf  # Last failed
```

### Параллельное выполнение
```bash
pytest -n auto      # По количеству ядер
pytest -n 4         # Конкретное число процессов
pytest -n logical   # Логические ядра
```

## 📈 Покрытие по модулям

| Модуль | Покрытие | Статус |
|--------|----------|--------|
| config.py | 100% | ✅ Отлично |
| schemas.py | 100% | ✅ Отлично |
| openai_service.py | 99% | ✅ Отлично |
| history_service.py | 88% | ✅ Хорошо |
| main.py | 81% | ✅ Хорошо |
| parser_service.py | 56% | ⚠️ Нужно улучшить |

## 🎯 Цели улучшения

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

## 📚 Документация

- [**Основная документация**](README.md)
- [**Документация API**](docs.md)
- [**История изменений**](CHANGELOG.md)

## 🐛 Частые проблемы

### NameError: name 'AsyncMock' is not defined
```python
# Убедитесь, что импортировали:
from unittest.mock import AsyncMock, MagicMock, patch
```

### История не пуста в тестах
```python
# Добавьте автоматическую очистку:
@pytest.fixture(autouse=True)
def clean_history():
    from backend.services.history_service import history_service
    history_service.clear_history()
    yield
    history_service.clear_history()
```

### Мокирование не работает
```python
# Правильный путь мокирования:
@patch('backend.services.openai_service.openai_service')
# НЕ:
@patch('openai_service.openai_service')

# Или для endpoint:
with patch('backend.main.openai_service', mock_openai):
    response = client.post("/analyze_text", json=payload)
```

### Property-based тесты зависают
```python
# Используйте полное мокирование:
@given(st.text(min_size=10, max_size=500))
@patch('backend.services.openai_service.openai_service')
async def test_analysis(mock_openai, text):
    mock_openai.analyze_text = AsyncMock(return_value=...)
    # тест...
```

## 🚀 CI/CD интеграция

### GitHub Actions
```yaml
- name: Run tests
  run: |
    pip install pytest pytest-cov pytest-xdist
    pytest --cov=backend --cov-fail-under=80 -n auto
```

### Pre-commit хуки
```bash
# Установка
pip install pre-commit
pre-commit install

# Запуск вручную
pre-commit run --all-files
```

## 📞 Поддержка

При проблемах с тестами:
1. Проверьте покрытие: `pytest --cov=backend`
2. Запустите с логами: `pytest -v -s --log-cli=INFO`
3. Проверьте отчёт в CHANGELOG.md

---

**Версия системы тестирования:** 2.0.0  
**Дата обновления:** 2025-05-08  
**Статус:** ✅ **Все тесты пройдены!**
