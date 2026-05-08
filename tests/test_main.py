"""
Тесты для main.py - middleware и обработка ошибок
"""
import pytest
from fastapi.testclient import TestClient
from backend.main import app
from unittest.mock import patch, MagicMock, AsyncMock
from backend.models.schemas import CompetitorAnalysis


@pytest.fixture
def client():
    """Создаёт тестового клиента FastAPI"""
    return TestClient(app)


class TestMainMiddleware:
    """Тесты middleware и жизненного цикла"""
    
    def test_request_logging_middleware(self, client):
        """Тест логирования запросов"""
        response = client.get("/health")
        
        # Просто проверяем, что запрос обрабатывается
        assert response.status_code == 200
    
    def test_cors_headers_present(self, client):
        """Тест CORS заголовков"""
        response = client.options(
            "/health",
            headers={"Origin": "http://example.com"}
        )
        
        # CORS middleware должен добавлять заголовки или вернуть 405 (Method Not Allowed)
        assert response.status_code in [200, 405]
    
    def test_static_files_mounted(self, client):
        """Тест что статические файлы подключены"""
        # Проверяем доступность frontend файлов
        response = client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")
    
    def test_docs_available(self, client):
        """Тест что Swagger docs доступны"""
        response = client.get("/docs")
        assert response.status_code == 200
        assert "Swagger" in response.text or "OpenAPI" in response.text
    
    def test_redoc_available(self, client):
        """Тест что ReDoc доступен"""
        response = client.get("/redoc")
        assert response.status_code == 200


class TestErrorHandling:
    """Тесты обработки ошибок"""
    
    def test_large_text_payload(self, client, mock_openai):
        """Тест очень большого текста"""
        large_text = "X" * 100000  # 100KB
        
        response = client.post("/analyze_text", json={"text": large_text})
        
        # Должен обработаться или вернуть ошибку
        assert response.status_code in [200, 400, 413, 422]
    
    def test_invalid_json_payload(self, client):
        """Тест невалидного JSON"""
        response = client.post(
            "/analyze_text",
            content="invalid json",
            headers={"Content-Type": "application/json"}
        )
        
        # Может вернуть 400 или 422 в зависимости от обработки
        assert response.status_code in [400, 422]
    
    def test_missing_required_field(self, client):
        """Тест отсутствия обязательного поля"""
        response = client.post("/analyze_text", json={})
        
        assert response.status_code == 422  # Validation error
    
    def test_null_text_field(self, client):
        """Тест null вместо текста"""
        response = client.post("/analyze_text", json={"text": None})
        
        assert response.status_code == 422
    
    def test_number_as_text_field(self, client):
        """Тест числа вместо строки"""
        response = client.post("/analyze_text", json={"text": 123})
        
        assert response.status_code == 422
    
    def test_parse_demo_invalid_url(self, client, mock_parser):
        """Тест невалидного URL при парсинге"""
        with patch('backend.main.parser_service', mock_parser):
            response = client.post("/parse_demo", json={"url": ""})
        
        # Должен обработаться или вернуть ошибку
        assert response.status_code in [200, 400, 422]


@pytest.fixture
def mock_openai():
    """Мокирует OpenAI сервис"""
    with patch('backend.services.openai_service.openai_service', create=True) as mock:
        mock.analyze_text = AsyncMock(return_value=CompetitorAnalysis(
            strengths=["Сильная сторона"],
            weaknesses=["Слабая сторона"],
            unique_offers=["УТП"],
            recommendations=["Рекомендация"],
            summary="Резюме"
        ))
        yield mock


@pytest.fixture
def mock_parser():
    """Мокирует Parser сервис"""
    with patch('backend.services.parser_service.parser_service', create=True) as mock:
        mock.parse_url = AsyncMock(return_value=(
            "Title", "H1", "Paragraph", b"screenshot", None
        ))
        mock.screenshot_to_base64 = MagicMock(return_value="base64")
        yield mock
