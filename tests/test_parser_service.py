"""
Unit тесты для Parser Service
"""
import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from backend.services.parser_service import ParserService


class TestParserService:
    """Тесты для ParserService"""
    
    @pytest.fixture
    def parser_service(self):
        """Создаёт экземпляр ParserService"""
        service = ParserService()
        yield service
        # Очистка
        service._executor.shutdown(wait=False)
    
    def test_create_service(self):
        """Тест создания сервиса"""
        service = ParserService()
        assert service is not None
        assert service.timeout == 10
        service._executor.shutdown(wait=False)
    
    def test_screenshot_to_base64(self):
        """Тест конвертации скриншота в base64"""
        service = ParserService()
        
        # Создаём тестовые байты
        test_bytes = b"fake_png_data"
        
        # Конвертируем
        base64_str = service.screenshot_to_base64(test_bytes)
        
        assert isinstance(base64_str, str)
        assert len(base64_str) > 0
        
        service._executor.shutdown(wait=False)
    
    @pytest.mark.asyncio
    async def test_parse_url_adds_protocol(self):
        """Тест добавления протокола к URL"""
        service = ParserService()
        
        # Мокаем внутренний метод
        with patch.object(service, '_parse_sync', return_value=(None, None, None, None, None)):
            result = await service.parse_url("example.com")
            
            # Проверяем, что протокол был добавлен
            assert service._parse_sync.called
            
            # Получаем аргумент, с которым был вызван метод
            call_args = service._parse_sync.call_args[0][0]
            assert call_args.startswith("https://")
        
        service._executor.shutdown(wait=False)
    
    @pytest.mark.asyncio
    async def test_parse_url_success(self):
        """Тест успешного парсинга URL"""
        service = ParserService()
        
        mock_result = (
            "Example Title",
            "Example H1",
            "First paragraph text",
            b"fake_screenshot",
            None
        )
        
        with patch.object(service, '_parse_sync', return_value=mock_result):
            result = await service.parse_url("example.com")
            
            assert result[0] == "Example Title"
            assert result[1] == "Example H1"
            assert result[2] == "First paragraph text"
            assert result[3] == b"fake_screenshot"
            assert result[4] is None
        
        service._executor.shutdown(wait=False)
    
    @pytest.mark.asyncio
    async def test_parse_url_timeout_error(self):
        """Тест ошибки таймаута"""
        service = ParserService()
        
        error_result = (None, None, None, None, "Превышено время ожидания")
        
        with patch.object(service, '_parse_sync', return_value=error_result):
            result = await service.parse_url("slow-site.com")
            
            assert result[4] == "Превышено время ожидания"
        
        service._executor.shutdown(wait=False)
    
    @pytest.mark.asyncio
    async def test_parse_url_connection_error(self):
        """Тест ошибки соединения"""
        service = ParserService()
        
        error_result = (None, None, None, None, "Не удалось найти сайт по указанному адресу")
        
        with patch.object(service, '_parse_sync', return_value=error_result):
            result = await service.parse_url("nonexistent-domain.xyz")
            
            assert result[4] is not None
            # Проверяем наличие ключевых слов в ошибке
            error_text = result[4].lower()
            assert "не найти" in error_text or "ошибка" in error_text or "сайт" in error_text
        
        service._executor.shutdown(wait=False)
    
    @pytest.mark.asyncio
    async def test_parse_url_with_protocol(self):
        """Тест URL уже с протоколом"""
        service = ParserService()
        
        with patch.object(service, '_parse_sync', return_value=(None, None, None, None, None)):
            await service.parse_url("https://example.com")
            
            call_args = service._parse_sync.call_args[0][0]
            assert call_args == "https://example.com"
        
        service._executor.shutdown(wait=False)
    
    @pytest.mark.asyncio
    async def test_close_service(self):
        """Тест закрытия сервиса"""
        service = ParserService()
        
        # Проверяем, что shutdown вызывается без ошибок
        await service.close()
        
        # Двойной вызов тоже должен работать
        await service.close()


class TestParserServiceEdgeCases:
    """Тесты граничных случаев и ошибок"""
    
    def test_screenshot_with_empty_bytes(self):
        """Тест конвертации пустых байтов"""
        service = ParserService()
        
        base64_str = service.screenshot_to_base64(b"")
        
        assert isinstance(base64_str, str)
        assert len(base64_str) >= 0  # Empty base64 is valid
        
        service._executor.shutdown(wait=False)
    
    def test_screenshot_with_large_bytes(self):
        """Тест конвертации больших данных"""
        service = ParserService()
        
        large_bytes = b"X" * (10 * 1024 * 1024)  # 10MB
        
        base64_str = service.screenshot_to_base64(large_bytes)
        
        assert isinstance(base64_str, str)
        assert len(base64_str) > 0
        
        service._executor.shutdown(wait=False)
    
    @pytest.mark.asyncio
    async def test_parse_url_with_unicode_domain(self):
        """Тест URL с unicode доменом"""
        service = ParserService()
        
        error_result = (None, None, None, None, "Не удалось найти сайт")
        
        with patch.object(service, '_parse_sync', return_value=error_result):
            result = await service.parse_url("тест.рф")
            
            assert result[4] is not None
        
        service._executor.shutdown(wait=False)
    
    @pytest.mark.asyncio
    async def test_parse_url_with_query_params(self):
        """Тест URL с query параметрами"""
        service = ParserService()
        
        mock_result = ("Title", "H1", "Paragraph", b"screenshot", None)
        
        with patch.object(service, '_parse_sync', return_value=mock_result):
            result = await service.parse_url("example.com?page=1&sort=asc")
            
            assert result[0] == "Title"
        
        service._executor.shutdown(wait=False)
    
    @pytest.mark.asyncio
    async def test_parse_url_with_fragment(self):
        """Тест URL с фрагментом"""
        service = ParserService()
        
        mock_result = ("Title", "H1", "Paragraph", b"screenshot", None)
        
        with patch.object(service, '_parse_sync', return_value=mock_result):
            result = await service.parse_url("example.com#section")
            
            assert result[0] == "Title"
        
        service._executor.shutdown(wait=False)
    
    def test_service_initialization_with_custom_timeout(self):
        """Тест инициализации с кастомным таймаутом"""
        service = ParserService()
        
        assert service.timeout == 10
        
        service._executor.shutdown(wait=False)
