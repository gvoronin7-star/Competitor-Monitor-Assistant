"""
Unit тесты для OpenAI Service
"""
import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from backend.services.openai_service import OpenAIService
from backend.models.schemas import CompetitorAnalysis, ImageAnalysis


class TestOpenAIService:
    """Тесты для OpenAIService"""
    
    @pytest.fixture
    def mock_settings(self):
        """Мокирует настройки"""
        with patch('backend.services.openai_service.settings') as mock:
            mock.proxy_api_base_url = "https://test.api.ru/openai/v1"
            mock.openai_model = "gpt-4o-mini"
            mock.openai_vision_model = "gpt-4o-mini"
            mock.proxy_api_key = "test_key_12345"
            yield mock
    
    def test_create_service(self, mock_settings):
        """Тест создания сервиса"""
        service = OpenAIService()
        assert service is not None
        assert service.model == "gpt-4o-mini"
        assert service.vision_model == "gpt-4o-mini"
    
    def test_parse_json_response_plain(self):
        """Тест парсинга простого JSON"""
        service = OpenAIService()
        
        json_str = '{"strengths": ["test"], "weaknesses": [], "unique_offers": [], "recommendations": [], "summary": "OK"}'
        result = service._parse_json_response(json_str)
        
        assert result["strengths"] == ["test"]
        assert result["weaknesses"] == []
    
    def test_parse_json_response_markdown(self):
        """Тест парсинга JSON из markdown блока"""
        service = OpenAIService()
        
        markdown_response = """
        Вот анализ:
        
        ```json
        {
            "strengths": ["сильная сторона"],
            "weaknesses": ["слабая сторона"],
            "unique_offers": [],
            "recommendations": [],
            "summary": "Резюме"
        }
        ```
        """
        
        result = service._parse_json_response(markdown_response)
        
        assert "strengths" in result
        assert result["strengths"] == ["сильная сторона"]
    
    def test_parse_json_response_invalid(self):
        """Тест парсинга невалидного JSON"""
        service = OpenAIService()
        
        invalid_json = "Это не JSON"
        result = service._parse_json_response(invalid_json)
        
        assert result == {}
    
    @pytest.mark.asyncio
    async def test_analyze_text_success(self, mock_settings):
        """Тест успешного анализа текста"""
        service = OpenAIService()
        
        # Мокируем ответ API
        mock_response = MagicMock()
        mock_response.choices[0].message.content = '''
        {
            "strengths": ["Сильная сторона 1"],
            "weaknesses": ["Слабая сторона 1"],
            "unique_offers": ["УТП 1"],
            "recommendations": ["Рекомендация 1"],
            "summary": "Общее резюме"
        }
        '''
        
        with patch.object(service.client.chat.completions, 'create', return_value=mock_response):
            result = await service.analyze_text("Тестовый текст")
            
            assert isinstance(result, CompetitorAnalysis)
            assert len(result.strengths) == 1
            assert result.summary == "Общее резюме"
    
    @pytest.mark.asyncio
    async def test_analyze_text_short(self, mock_settings):
        """Тест анализа короткого текста"""
        service = OpenAIService()
        
        mock_response = MagicMock()
        mock_response.choices[0].message.content = '''
        {
            "strengths": [],
            "weaknesses": [],
            "unique_offers": [],
            "recommendations": [],
            "summary": "Текст слишком короткий"
        }
        '''
        
        with patch.object(service.client.chat.completions, 'create', return_value=mock_response):
            result = await service.analyze_text("короткий")
            
            assert result.summary == "Текст слишком короткий"
    
    @pytest.mark.asyncio
    async def test_analyze_image_success(self, mock_settings):
        """Тест успешного анализа изображения"""
        service = OpenAIService()
        
        mock_response = MagicMock()
        mock_response.choices[0].message.content = '''
        {
            "description": "Рекламный баннер с синим фоном",
            "marketing_insights": ["Хорошая цветовая схема"],
            "visual_style_score": 8,
            "visual_style_analysis": "Современный дизайн",
            "recommendations": ["Добавить CTA"]
        }
        '''
        
        with patch.object(service.client.chat.completions, 'create', return_value=mock_response):
            result = await service.analyze_image(
                image_base64="fake_base64_string",
                mime_type="image/jpeg"
            )
            
            assert isinstance(result, ImageAnalysis)
            assert result.visual_style_score == 8
            assert "Рекламный" in result.description
    
    @pytest.mark.asyncio
    async def test_analyze_parsed_content_empty(self, mock_settings):
        """Тест анализа пустого контента"""
        service = OpenAIService()
        
        result = await service.analyze_parsed_content(
            title=None,
            h1=None,
            paragraph=None
        )
        
        assert result.summary == "Не удалось извлечь контент для анализа"
    
    @pytest.mark.asyncio
    async def test_analyze_parsed_content_with_title(self, mock_settings):
        """Тест анализа контента с title"""
        service = OpenAIService()
        
        mock_response = MagicMock()
        mock_response.choices[0].message.content = '''
        {
            "strengths": ["Хороший заголовок"],
            "weaknesses": [],
            "unique_offers": [],
            "recommendations": [],
            "summary": "Анализ по title"
        }
        '''
        
        with patch.object(service.client.chat.completions, 'create', return_value=mock_response):
            result = await service.analyze_parsed_content(
                title="Example Title",
                h1=None,
                paragraph=None
            )
            
            assert result.summary == "Анализ по title"
    
    @pytest.mark.asyncio
    async def test_analyze_website_screenshot(self, mock_settings):
        """Тест анализа скриншота сайта"""
        service = OpenAIService()
        
        mock_response = MagicMock()
        mock_response.choices[0].message.content = '''
        {
            "strengths": ["Хороший UX"],
            "weaknesses": ["Нет цен"],
            "unique_offers": ["Бесплатная доставка"],
            "recommendations": ["Добавить отзывы"],
            "summary": "Сайт выглядит современно"
        }
        '''
        
        with patch.object(service.client.chat.completions, 'create', return_value=mock_response):
            result = await service.analyze_website_screenshot(
                screenshot_base64="fake_screenshot_base64",
                url="https://example.com",
                title="Example",
                h1="Main Heading",
                first_paragraph="Текст страницы"
            )
            
            assert isinstance(result, CompetitorAnalysis)
            assert len(result.strengths) == 1
            assert "Бесплатная доставка" in result.unique_offers
    
    @pytest.mark.asyncio
    async def test_analyze_text_api_error(self, mock_settings):
        """Тест ошибки API при анализе текста"""
        service = OpenAIService()
        
        with patch.object(service.client.chat.completions, 'create', side_effect=Exception("API Error")):
            with pytest.raises(Exception) as exc_info:
                await service.analyze_text("Тест")
            
            assert "API Error" in str(exc_info.value)
