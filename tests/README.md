# Система тестирования Competitor Monitor

## 📋 Обзор

Система тестирования включает в себя:

- **Unit тесты** для отдельных модулей и сервисов
- **Интеграционные тесты** для API эндпоинтов
- **Тесты покрытия** для контроля качества кода

## 📁 Структура тестов

```
tests/
├── __init__.py
├── conftest.py                 # Общие фикстуры и настройки
├── test_schemas.py             # Тесты Pydantic моделей
├── test_config.py              # Тесты конфигурации
├── test_history_service.py     # Тесты сервиса истории
├── test_parser_service.py      # Тесты сервиса парсинга
├── test_openai_service.py      # Тесты OpenAI сервиса
└── test_api.py                 # Интеграционные тесты API
```

## 🚀 Установка зависимостей

```bash
# Установка тестовых зависимостей
pip install -r requirements-test.txt
```

## ▶️ Запуск тестов

### Базовый запуск

```bash
# Запуск всех тестов
pytest

# Запуск с подробным выводом
pytest -v

# Запуск с отображением прогресса
pytest -v --progress
```

### Запуск конкретных тестов

```bash
# Запуск теста конкретного файла
pytest tests/test_schemas.py

# Запуск конкретного теста
pytest tests/test_schemas.py::TestTextAnalysisRequest::test_valid_request

# Запуск по метке
pytest -m unit
pytest -m integration
```

### Запуск с покрытием кода

```bash
# Покрытие всего проекта
pytest --cov=backend --cov-report=html

# Покрытие с отчётом в терминале
pytest --cov=backend --cov-report=term-missing

# Отказ от тестов с низким покрытием
pytest --cov=backend --cov-fail-under=80
```

### Режимы выполнения

```bash
# Исключить медленные тесты
pytest -m "not slow"

# Запустить только интеграционные тесты
pytest -m integration

# Запустить только unit тесты
pytest -m unit
```

### Отладка тестов

```bash
# Пауза на ошибках
pytest -v --pdb

# Вывод логов
pytest -v -s --log-cli-level=INFO

# Запуск только последних неудачных тестов
pytest --lf
```

## 📊 Генерация отчёта о покрытии

```bash
# HTML отчёт
pytest --cov=backend --cov-report=html

# Открыть в браузере
# Windows:
start htmlcov\index.html

# Linux:
xdg-open htmlcov/index.html

# macOS:
open htmlcov/index.html
```

## 🧪 Типы тестов

### Unit тесты

Тестируют отдельные компоненты изолированно:

- **test_schemas.py** - Валидация Pydantic моделей
- **test_config.py** - Настройки приложения
- **test_history_service.py** - Логика работы с историей
- **test_parser_service.py** - Парсинг веб-страниц
- **test_openai_service.py** - Анализ через AI

### Интеграционные тесты

Тестируют взаимодействие компонентов:

- **test_api.py** - Все API эндпоинты
  - `/health` - Проверка работоспособности
  - `/analyze_text` - Анализ текста
  - `/analyze_image` - Анализ изображений
  - `/parse_demo` - Парсинг сайтов
  - `/history` - Работа с историей

## 🔧 Фикстуры

### Общие фикстуры (`conftest.py`)

```python
# test_env - Тестовое окружение
# sample_text - Пример текста для тестов
# sample_url - Пример URL для тестов
```

### Специфичные фикстуры

```python
# test_api.py
# client - TestClient для FastAPI
# mock_openai_service - Мокированный OpenAI сервис
# mock_parser_service - Мокированный Parser сервис
```

## 📝 Написание новых тестов

### Шаблон unit теста

```python
import pytest
from backend.module import MyClass

class TestMyClass:
    def test_something(self):
        # Arrange
        obj = MyClass()
        
        # Act
        result = obj.do_something()
        
        # Assert
        assert result == expected_value
```

### Шаблон интеграционного теста API

```python
def test_endpoint_success(client, mock_services):
    payload = {"key": "value"}
    response = client.post("/endpoint", json=payload)
    
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
```

## 🛡️ Мокирование

### Мокирование OpenAI сервиса

```python
from unittest.mock import patch, MagicMock

@patch('backend.services.openai_service.openai_service')
def test_analyze_text(mock_openai):
    mock_openai.analyze_text = AsyncMock(return_value=expected_result)
    
    response = client.post("/analyze_text", json={"text": "test"})
    assert response.status_code == 200
```

### Мокирование Parser сервиса

```python
@patch('backend.services.parser_service.parser_service')
def test_parse_url(mock_parser):
    mock_parser.parse_url = AsyncMock(return_value=(
        "Title", "H1", "Paragraph", b"screenshot", None
    ))
    
    response = client.post("/parse_demo", json={"url": "example.com"})
```

## 🎯 Критерии качества

### Покрытие кода

- Минимально допустимое: **70%**
- Целевое: **85%**
- Отличное: **95%+**

### Время выполнения

- Unit тесты: < 5 секунд
- Интеграционные тесты: < 30 секунд
- Полный прогон: < 2 минут

### Стандарты

- Все тесты должны проходить
- Нет флейк-тестов (нестабильных)
- Понятные имена тестов
- Изолированные тесты (не зависят друг от друга)

## 🔍 CI/CD интеграция

### GitHub Actions пример

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install -r requirements-test.txt
      - name: Run tests
        run: pytest --cov=backend --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v2
```

## 🐛 Частые проблемы и решения

### Проблемы с асинхронностью

```bash
# Убедитесь, что установлен pytest-asyncio
pip install pytest-asyncio

# Используйте asyncio_mode = auto в pytest.ini
```

### Конфликты фикстур

```python
# Используйте scope для изоляции
@pytest.fixture(scope="function")  # новая инстансия для каждого теста
def my_fixture():
    ...
```

### Медленные тесты

```python
# Пометьте медленные тесты
@pytest.mark.slow
def test_slow_test():
    ...

# Исключите их при обычном запуске
pytest -m "not slow"
```

## 📚 Дополнительные ресурсы

- [Pytest документация](https://docs.pytest.org/)
- [FastAPI тестирование](https://fastapi.tiangolo.com/tutorial/testing/)
- [Mock documentation](https://docs.python.org/3/library/unittest.mock.html)
