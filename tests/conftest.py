"""
Pytest конфигурация
"""
import pytest
import os
import sys

# Добавляем корень проекта в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture(scope="session")
def test_env():
    """Настройка тестового окружения"""
    os.environ.setdefault("PROXY_API_KEY", "test_key_for_testing")
    os.environ.setdefault("OPENAI_MODEL", "gpt-4o-mini")
    os.environ.setdefault("API_HOST", "localhost")
    os.environ.setdefault("API_PORT", "8001")
    
    return {
        "proxy_api_key": "test_key_for_testing",
        "openai_model": "gpt-4o-mini"
    }


@pytest.fixture
def sample_text():
    """Пример текста для тестов"""
    return """
    Наша компания предлагает уникальные решения для бизнеса. 
    Мы работаем на рынке 10 лет и обслуживаем более 1000 клиентов. 
    Наши преимущества: быстрая доставка, гарантия качества, 
    индивидуальный подход к каждому клиенту.
    """


@pytest.fixture
def sample_url():
    """Пример URL для тестов"""
    return "example.com"
