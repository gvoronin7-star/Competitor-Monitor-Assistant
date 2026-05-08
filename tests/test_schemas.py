"""
Unit тесты для Pydantic схем и моделей
"""
import pytest
from datetime import datetime
from backend.models.schemas import (
    TextAnalysisRequest,
    ParseDemoRequest,
    CompetitorAnalysis,
    ImageAnalysis,
    ParsedContent,
    TextAnalysisResponse,
    ImageAnalysisResponse,
    ParseDemoResponse,
    HistoryItem,
    HistoryResponse
)


class TestTextAnalysisRequest:
    """Тесты для TextAnalysisRequest"""
    
    def test_valid_request(self):
        """Тест корректного запроса"""
        request = TextAnalysisRequest(text="Тестовый текст для анализа")
        assert request.text == "Тестовый текст для анализа"
    
    def test_text_too_short(self):
        """Тест слишком короткого текста"""
        with pytest.raises(Exception):
            TextAnalysisRequest(text="корот")
    
    def test_empty_text(self):
        """Тест пустого текста"""
        with pytest.raises(Exception):
            TextAnalysisRequest(text="")
    
    def test_long_text(self):
        """Тест длинного текста"""
        long_text = "Тест " * 1000
        request = TextAnalysisRequest(text=long_text)
        assert len(request.text) == 5000


class TestParseDemoRequest:
    """Тесты для ParseDemoRequest"""
    
    def test_valid_url(self):
        """Тест корректного URL"""
        request = ParseDemoRequest(url="example.com")
        assert request.url == "example.com"
    
    def test_url_with_protocol(self):
        """Тест URL с протоколом"""
        request = ParseDemoRequest(url="https://example.com")
        assert request.url == "https://example.com"
    
    def test_empty_url(self):
        """Тест пустого URL"""
        # Pydantic позволяет пустые строки по умолчанию
        # Проверяем, что URL принимается (валидация на уровне API)
        request = ParseDemoRequest(url="")
        assert request.url == ""


class TestCompetitorAnalysis:
    """Тесты для CompetitorAnalysis"""
    
    def test_full_analysis(self):
        """Тест полного анализа"""
        analysis = CompetitorAnalysis(
            strengths=["Сильная сторона 1", "Сильная сторона 2"],
            weaknesses=["Слабая сторона 1"],
            unique_offers=["УТП 1", "УТП 2", "УТП 3"],
            recommendations=["Рекомендация 1"],
            summary="Общее резюме"
        )
        
        assert len(analysis.strengths) == 2
        assert len(analysis.weaknesses) == 1
        assert len(analysis.unique_offers) == 3
        assert len(analysis.recommendations) == 1
        assert analysis.summary == "Общее резюме"
    
    def test_empty_analysis(self):
        """Тест пустого анализа"""
        analysis = CompetitorAnalysis()
        
        assert analysis.strengths == []
        assert analysis.weaknesses == []
        assert analysis.unique_offers == []
        assert analysis.recommendations == []
        assert analysis.summary == ""


class TestImageAnalysis:
    """Тесты для ImageAnalysis"""
    
    def test_valid_analysis(self):
        """Тест корректного анализа изображения"""
        analysis = ImageAnalysis(
            description="Рекламный баннер",
            marketing_insights=["Инсайт 1", "Инсайт 2"],
            visual_style_score=8,
            visual_style_analysis="Современный дизайн",
            recommendations=["Рекомендация 1"]
        )
        
        assert analysis.visual_style_score == 8
        assert len(analysis.marketing_insights) == 2
    
    def test_score_boundary_min(self):
        """Тест минимальной границы оценки"""
        analysis = ImageAnalysis(
            description="Test",
            visual_style_score=0
        )
        assert analysis.visual_style_score == 0
    
    def test_score_boundary_max(self):
        """Тест максимальной границы оценки"""
        analysis = ImageAnalysis(
            description="Test",
            visual_style_score=10
        )
        assert analysis.visual_style_score == 10
    
    def test_score_out_of_range(self):
        """Тест оценки вне диапазона"""
        with pytest.raises(Exception):
            ImageAnalysis(
                description="Test",
                visual_style_score=11
            )
        
        with pytest.raises(Exception):
            ImageAnalysis(
                description="Test",
                visual_style_score=-1
            )


class TestParsedContent:
    """Тесты для ParsedContent"""
    
    def test_full_content(self):
        """Тест полного контента"""
        content = ParsedContent(
            url="https://example.com",
            title="Example Title",
            h1="Example H1",
            first_paragraph="Первый абзац текста",
            analysis=CompetitorAnalysis(summary="Анализ"),
            error=None
        )
        
        assert content.url == "https://example.com"
        assert content.title == "Example Title"
        assert content.analysis is not None
    
    def test_minimal_content(self):
        """Тест минимального контента"""
        content = ParsedContent(url="https://example.com")
        
        assert content.url == "https://example.com"
        assert content.title is None
        assert content.h1 is None
        assert content.first_paragraph is None
        assert content.analysis is None


class TestResponseModels:
    """Тесты для моделей ответов API"""
    
    def test_text_analysis_response_success(self):
        """Тест успешного ответа на анализ текста"""
        response = TextAnalysisResponse(
            success=True,
            analysis=CompetitorAnalysis(summary="OK")
        )
        
        assert response.success is True
        assert response.error is None
    
    def test_text_analysis_response_error(self):
        """Тест ошибочного ответа"""
        response = TextAnalysisResponse(
            success=False,
            error="Ошибка API"
        )
        
        assert response.success is False
        assert response.error == "Ошибка API"
    
    def test_image_analysis_response(self):
        """Тест ответа на анализ изображения"""
        response = ImageAnalysisResponse(
            success=True,
            analysis=ImageAnalysis(
                description="Test",
                visual_style_score=7
            )
        )
        
        assert response.success is True
        assert response.analysis.visual_style_score == 7
    
    def test_parse_demo_response_success(self):
        """Тест успешного ответа парсинга"""
        response = ParseDemoResponse(
            success=True,
            data=ParsedContent(url="https://example.com")
        )
        
        assert response.success is True
        assert response.data is not None
    
    def test_parse_demo_response_error(self):
        """Тест ошибочного ответа парсинга"""
        response = ParseDemoResponse(
            success=False,
            error="Timeout error"
        )
        
        assert response.success is False
        assert response.error == "Timeout error"


class TestHistoryModels:
    """Тесты для моделей истории"""
    
    def test_history_item(self):
        """Тест элемента истории"""
        item = HistoryItem(
            id="550e8400-e29b-41d4-a716-446655440000",
            timestamp=datetime.now(),
            request_type="text",
            request_summary="Тестовый запрос",
            response_summary="Тестовый ответ"
        )
        
        assert item.request_type in ["text", "image", "parse"]
        assert len(item.id) > 0
    
    def test_history_response(self):
        """Тест ответа истории"""
        item = HistoryItem(
            id="1",
            timestamp=datetime.now(),
            request_type="text",
            request_summary="Test",
            response_summary="Test"
        )
        
        response = HistoryResponse(
            items=[item],
            total=1
        )
        
        assert len(response.items) == 1
        assert response.total == 1
    
    def test_empty_history(self):
        """Тест пустой истории"""
        response = HistoryResponse(items=[], total=0)
        
        assert len(response.items) == 0
        assert response.total == 0
