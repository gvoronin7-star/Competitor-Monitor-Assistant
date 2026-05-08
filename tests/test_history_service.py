"""
Unit тесты для History Service
"""
import pytest
import json
import os
import tempfile
from pathlib import Path
from datetime import datetime
from unittest.mock import patch, MagicMock

from backend.services.history_service import HistoryService
from backend.models.schemas import HistoryItem


class TestHistoryService:
    """Тесты для HistoryService"""
    
    @pytest.fixture
    def temp_history_file(self):
        """Создаёт временный файл для тестов"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            f.write('[]')
            temp_path = f.name
        
        yield temp_path
        
        # Очистка после теста
        if os.path.exists(temp_path):
            os.unlink(temp_path)
    
    @pytest.fixture
    def history_service(self, temp_history_file):
        """Создаёт экземпляр HistoryService с временным файлом"""
        import tempfile
        temp_path = temp_history_file
        
        # Создаём новый файл для каждого теста
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            f.write('[]')
            new_temp_path = f.name
        
        try:
            with patch('backend.config.settings.history_file', new_temp_path):
                service = HistoryService()
                yield service
        finally:
            # Очистка
            if os.path.exists(new_temp_path):
                os.unlink(new_temp_path)
    
    def test_create_service(self, history_service):
        """Тест создания сервиса"""
        assert history_service is not None
        assert history_service.max_items == 10
    
    def test_add_entry(self, history_service):
        """Тест добавления записи"""
        item = history_service.add_entry(
            request_type="text",
            request_summary="Тестовый запрос",
            response_summary="Тестовый ответ"
        )
        
        assert item is not None
        assert item.request_type == "text"
        assert len(item.id) > 0
        assert isinstance(item.timestamp, datetime)
    
    def test_add_entry_long_summaries(self, history_service):
        """Тест обрезки длинных суммаризаций"""
        long_request = "X" * 300
        long_response = "Y" * 600
        
        item = history_service.add_entry(
            request_type="parse",
            request_summary=long_request,
            response_summary=long_response
        )
        
        assert len(item.request_summary) <= 200
        assert len(item.response_summary) <= 500
    
    def test_get_history_empty(self, history_service):
        """Тест получения пустой истории"""
        history = history_service.get_history()
        assert len(history) == 0
    
    def test_get_history_after_adding(self, history_service):
        """Тест получения истории после добавления"""
        history_service.add_entry(
            request_type="text",
            request_summary="Запрос 1",
            response_summary="Ответ 1"
        )
        
        history_service.add_entry(
            request_type="image",
            request_summary="Запрос 2",
            response_summary="Ответ 2"
        )
        
        history = history_service.get_history()
        assert len(history) == 2
        assert history[0].request_type == "image"  # Новая запись в начале
    
    def test_max_history_limit(self, history_service):
        """Тест ограничения количества записей"""
        # Добавляем 15 записей (больше лимита в 10)
        for i in range(15):
            history_service.add_entry(
                request_type="text",
                request_summary=f"Запрос {i}",
                response_summary=f"Ответ {i}"
            )
        
        history = history_service.get_history()
        assert len(history) == 10  # Только последние 10
    
    def test_clear_history(self, history_service):
        """Тест очистки истории"""
        # Добавляем записи
        for i in range(5):
            history_service.add_entry(
                request_type="text",
                request_summary=f"Запрос {i}",
                response_summary=f"Ответ {i}"
            )
        
        # Очищаем
        history_service.clear_history()
        
        # Проверяем
        history = history_service.get_history()
        assert len(history) == 0
    
    def test_different_request_types(self, history_service):
        """Тест разных типов запросов"""
        history_service.add_entry("text", "Текст", "Ответ текста")
        history_service.add_entry("image", "Изображение", "Ответ изображения")
        history_service.add_entry("parse", "URL", "Ответ парсинга")
        
        history = history_service.get_history()
        
        types = [item.request_type for item in history]
        assert "text" in types
        assert "image" in types
        assert "parse" in types
    
    def test_file_persistence(self, temp_history_file):
        """Тест сохранения данных в файле"""
        # Создаём отдельный сервис для этого теста
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            f.write('[]')
            temp_path = f.name
        
        try:
            with patch('backend.config.settings.history_file', temp_path):
                service1 = HistoryService()
                service1.add_entry("text", "Запрос", "Ответ")
                
                # Создаём новый экземпляр
                service2 = HistoryService()
                history = service2.get_history()
                
                assert len(history) == 1
                assert history[0].request_summary == "Запрос"
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)
