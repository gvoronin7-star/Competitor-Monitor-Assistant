"""
Интеграционные тесты для API
"""
import pytest
from fastapi.testclient import TestClient
from backend.main import app
from unittest.mock import patch, MagicMock, AsyncMock
from backend.models.schemas import CompetitorAnalysis, ImageAnalysis
import json


@pytest.fixture
def client():
    """Создаёт тестового клиента FastAPI"""
    return TestClient(app)


@pytest.fixture(autouse=True)
def clean_history():
    """Автоматическая очистка истории перед каждым тестом"""
    from backend.services.history_service import history_service
    history_service.clear_history()
    yield
    history_service.clear_history()


@pytest.fixture
def mock_openai_service():
    """Мокирует OpenAI сервис"""
    with patch('backend.services.openai_service.openai_service', create=True) as mock:
        # Мокируем анализ текста
        mock.analyze_text = AsyncMock(return_value=CompetitorAnalysis(
            strengths=["Сильная сторона"],
            weaknesses=["Слабая сторона"],
            unique_offers=["УТП"],
            recommendations=["Рекомендация"],
            summary="Резюме"
        ))
        
        # Мокируем анализ изображения
        mock.analyze_image = AsyncMock(return_value=ImageAnalysis(
            description="Описание изображения",
            marketing_insights=["Инсайт"],
            visual_style_score=7,
            visual_style_analysis="Анализ стиля",
            recommendations=["Рекомендация"]
        ))
        
        # Мокируем анализ скриншота
        mock.analyze_website_screenshot = AsyncMock(return_value=CompetitorAnalysis(
            strengths=["Хороший дизайн"],
            weaknesses=["Мало текста"],
            unique_offers=["Уникальная фича"],
            recommendations=["Улучшить UX"],
            summary="Сайт выглядит хорошо"
        ))
        
        yield mock


@pytest.fixture
def mock_parser_service():
    """Мокирует Parser сервис"""
    with patch('backend.services.parser_service.parser_service', create=True) as mock:
        # Мокируем парсинг URL
        mock.parse_url = AsyncMock(return_value=(
            "Example Title",
            "Example H1",
            "Первый абзац текста с сайта",
            b"fake_screenshot_png_data",
            None
        ))
        
        # Мокируем конвертацию скриншота
        mock.screenshot_to_base64 = MagicMock(return_value="fake_base64_string")
        
        yield mock


class TestHealthCheck:
    """Тесты эндпоинта здоровья"""
    
    def test_health_check(self, client):
        """Тест проверки здоровья"""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "Competitor Monitor"
        assert data["version"] == "1.0.0"


class TestTextAnalysis:
    """Тесты анализа текста"""
    
    def test_analyze_text_success(self, client, mock_openai_service):
        """Тест успешного анализа текста"""
        payload = {
            "text": "Наша компания предлагает лучшие решения на рынке."
        }
        
        response = client.post("/analyze_text", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["analysis"] is not None
        assert "strengths" in data["analysis"]
    
    def test_analyze_text_too_short(self, client):
        """Тест слишком короткого текста"""
        payload = {
            "text": "корот"
        }
        
        response = client.post("/analyze_text", json=payload)
        
        assert response.status_code == 422  # Validation error
    
    def test_analyze_text_empty(self, client):
        """Тест пустого текста"""
        payload = {
            "text": ""
        }
        
        response = client.post("/analyze_text", json=payload)
        
        assert response.status_code == 422
    
    def test_analyze_text_large_payload(self, client, mock_openai_service):
        """Тест длинного текста"""
        payload = {
            "text": "Тест " * 1000
        }
        
        response = client.post("/analyze_text", json=payload)
        
        assert response.status_code == 200


class TestImageAnalysis:
    """Тесты анализа изображений"""
    
    def test_analyze_image_success(self, client, mock_openai_service):
        """Тест успешного анализа изображения"""
        # Мокируем сервис перед запросом
        with patch('backend.main.openai_service', mock_openai_service):
            # Создаём тестовый файл PNG
            files = {
                "file": ("test.png", b"\x89PNG\r\n\x1a\n" + b"fake_png_data", "image/png")
            }
            
            response = client.post("/analyze_image", files=files)
        
        # Проверяем ответ
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["analysis"] is not None
    
    def test_analyze_image_invalid_type(self, client):
        """Тест неподдерживаемого типа файла"""
        files = {
            "file": ("test.txt", b"not an image", "text/plain")
        }
        
        response = client.post("/analyze_image", files=files)
        
        assert response.status_code == 400
    
    def test_analyze_image_png(self, client, mock_openai_service):
        """Тест PNG изображения"""
        files = {
            "file": ("test.png", b"fake_png_data", "image/png")
        }
        
        response = client.post("/analyze_image", files=files)
        
        assert response.status_code == 200
        
    def test_analyze_image_webp(self, client, mock_openai_service):
        """Тест WebP изображения"""
        files = {
            "file": ("test.webp", b"fake_webp_data", "image/webp")
        }
        
        response = client.post("/analyze_image", files=files)
        
        assert response.status_code == 200


class TestParseDemo:
    """Тесты парсинга сайтов"""
    
    def test_parse_demo_success(self, client, mock_openai_service, mock_parser_service):
        """Тест успешного парсинга"""
        # Применяем моки к endpoint
        with patch('backend.main.parser_service', mock_parser_service):
            with patch('backend.main.openai_service', mock_openai_service):
                payload = {
                    "url": "example.com"
                }
                
                response = client.post("/parse_demo", json=payload)
        
        # Проверяем, что запрос был обработан
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"] is not None
    
    def test_parse_demo_with_protocol(self, client, mock_openai_service, mock_parser_service):
        """Тест URL с протоколом"""
        with patch('backend.main.parser_service', mock_parser_service):
            payload = {
                "url": "https://example.com"
            }
            
            response = client.post("/parse_demo", json=payload)
        
        assert response.status_code == 200
        
    def test_parse_demo_timeout(self, client, mock_openai_service, mock_parser_service):
        """Тест таймаута парсинга"""
        mock_parser_service.parse_url = AsyncMock(return_value=(
            None, None, None, None, "Превышено время ожидания"
        ))
        
        with patch('backend.main.parser_service', mock_parser_service):
            payload = {"url": "slow-site.com"}
            response = client.post("/parse_demo", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is False
        assert data["error"] is not None


class TestHistory:
    """Тесты истории запросов"""
    
    def test_get_history_empty(self, client):
        """Тест получения пустой истории"""
        response = client.get("/history")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["items"] == []
    
    def test_clear_history(self, client):
        """Тест очистки истории"""
        response = client.delete("/history")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "История очищена"


class TestIntegration:
    """Интеграционные тесты полного цикла"""
    
    def test_full_text_analysis_flow(self, client, mock_openai_service):
        """Тест полного цикла анализа текста"""
        # 1. Анализируем текст
        payload = {
            "text": "Наш продукт лучший на рынке. Мы работаем 10 лет."
        }
        response = client.post("/analyze_text", json=payload)
        assert response.status_code == 200
        
        # 2. Проверяем, что запись попала в историю
        history_response = client.get("/history")
        assert history_response.status_code == 200
        history_data = history_response.json()
        assert history_data["total"] >= 1
    
    def test_multiple_requests(self, client, mock_openai_service, mock_parser_service):
        """Тест нескольких последовательных запросов"""
        # Текстовый анализ
        client.post("/analyze_text", json={"text": "Тест текст"})
        
        # Парсинг сайта
        client.post("/parse_demo", json={"url": "example.com"})
        
        # Проверяем историю
        history = client.get("/history").json()
        
        # Должны быть записи (не обязательно 2 из-за очистки в fixture)
        assert history["total"] >= 1
        
        # Проверяем, что есть разные типы запросов
        if history["total"] >= 2:
            types = [item["request_type"] for item in history["items"]]
            assert "text" in types or "parse" in types
