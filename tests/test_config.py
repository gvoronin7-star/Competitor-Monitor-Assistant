"""
Unit тесты для Config и логирования
"""
import pytest
import os
from backend.config import settings, logger


class TestSettings:
    """Тесты для конфигурации"""
    
    def test_api_host(self):
        """Тест хоста API"""
        assert settings.api_host is not None
        assert isinstance(settings.api_host, str)
    
    def test_api_port(self):
        """Тест порта API"""
        assert settings.api_port == 8000
        assert isinstance(settings.api_port, int)
    
    def test_proxy_api_base_url(self):
        """Тест базового URL ProxyAPI"""
        assert settings.proxy_api_base_url == "https://api.proxyapi.ru/openai/v1"
    
    def test_openai_model_default(self):
        """Тест модели OpenAI по умолчанию"""
        assert settings.openai_model in ["gpt-4o-mini", "gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"]
    
    def test_history_file(self):
        """Тест файла истории"""
        assert settings.history_file == "history.json"
    
    def test_max_history_items(self):
        """Тест максимального количества записей истории"""
        assert settings.max_history_items == 10
    
    def test_parser_timeout(self):
        """Тест таймаута парсера"""
        assert settings.parser_timeout == 10
    
    def test_parser_user_agent(self):
        """Тест User-Agent парсера"""
        assert "Mozilla" in settings.parser_user_agent
    
    def test_proxy_api_key_present(self):
        """Тест наличия API ключа"""
        # Если ключ не задан - это нормально для тестов
        # Ключ должен быть задан для продакшена
        assert hasattr(settings, 'proxy_api_key')


class TestLogging:
    """Тесты для логирования"""
    
    def test_logger_exists(self):
        """Тест наличия логгера"""
        assert logger is not None
    
    def test_logger_name(self):
        """Тест имени логгера"""
        assert "competitor_monitor" in logger.name
    
    def test_log_level(self):
        """Тест уровня логирования"""
        assert logger.level <= 20  # INFO level or lower
