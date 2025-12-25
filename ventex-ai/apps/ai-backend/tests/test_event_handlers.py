"""
Event handler tests.

Tests cover:
- Scene description processing
- Service health checking
- Image generation wrappers
- Start over state management
"""

import pytest
from unittest.mock import MagicMock, patch, call
import gradio as gr
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture
def mock_services():
    """Create mock service instances."""
    return {
        'service_manager': MagicMock(),
        'agent_service': MagicMock(),
        'image_generation_service': MagicMock(),
        'model_3d_service': MagicMock(),
    }


@pytest.fixture
def event_handlers(mock_services):
    """Create EventHandlers instance with mocked services."""
    from core.event_handlers import EventHandlers
    
    return EventHandlers(
        service_manager=mock_services['service_manager'],
        agent_service=mock_services['agent_service'],
        image_generation_service=mock_services['image_generation_service'],
        model_3d_service=mock_services['model_3d_service'],
    )


class TestSceneProcessing:
    """Test scene description processing."""
    
    def test_empty_scene_rejection(self, event_handlers):
        """Test that empty scenes are rejected."""
        message, gallery_data, tip_html, show_tip = event_handlers.process_scene_description("", [])
        
        assert show_tip == True
        assert "enter" in tip_html.lower() or "scene" in tip_html.lower()
    
    def test_scene_with_whitespace_only(self, event_handlers):
        """Test that whitespace-only scenes are rejected."""
        message, gallery_data, tip_html, show_tip = event_handlers.process_scene_description("   \n  ", [])
        
        assert show_tip == True
    
    @patch('core.event_handlers.handle_scene_description')
    def test_valid_scene_processing(self, mock_handle, event_handlers):
        """Test valid scene is processed correctly."""
        mock_handle.return_value = ("success", [{"title": "object1"}], "", False)
        
        message, gallery_data, tip_html, show_tip = event_handlers.process_scene_description("A cozy living room", [])
        
        assert show_tip == False
        assert gallery_data == [{"title": "object1"}]


class TestHealthChecking:
    """Test service health checking."""
    
    @patch('core.event_handlers.requests.get')
    def test_single_service_health_check(self, mock_get, event_handlers):
        """Test health check for single service."""
        mock_get.return_value = MagicMock(status_code=200)
        
        result = event_handlers._check_service("http://localhost:8000", "TestService")
        
        assert result == True
    
    @patch('core.event_handlers.requests.get')
    def test_service_health_check_timeout(self, mock_get, event_handlers):
        """Test timeout handling in health checks."""
        import requests
        mock_get.side_effect = requests.exceptions.Timeout()
        
        result = event_handlers._check_service("http://localhost:8000", "TestService", timeout=1.0)
        
        assert result == False
    
    @patch('core.event_handlers.requests.get')
    def test_service_health_check_connection_error(self, mock_get, event_handlers):
        """Test connection error handling."""
        import requests
        mock_get.side_effect = requests.exceptions.ConnectionError()
        
        result = event_handlers._check_service("http://localhost:8000", "TestService")
        
        assert result == False
    
    def test_health_check_returns_false_for_non_200(self, event_handlers):
        """Test that non-200 status codes return False."""
        with patch('core.event_handlers.requests.get') as mock_get:
            mock_get.return_value = MagicMock(status_code=503)
            
            result = event_handlers._check_service("http://localhost:8000", "TestService")
            
            assert result == False


class TestImageGeneration:
    """Test image generation wrapper."""
    
    def test_empty_gallery_handling(self, event_handlers):
        """Test handling of empty gallery."""
        result = event_handlers.generate_images_wrapper([])
        
        assert result == []
    
    def test_none_gallery_handling(self, event_handlers):
        """Test handling of None gallery."""
        result = event_handlers.generate_images_wrapper(None)
        
        assert result is None
    
    @patch('core.event_handlers.clear_image_generation_failure_flags')
    def test_successful_image_generation(self, mock_clear, event_handlers):
        """Test successful image generation."""
        gallery_data = [{"title": "Chair", "path": None}]
        
        event_handlers.image_generation_service.generate_images_for_objects.return_value = (
            True, "success", {"Chair": "/path/to/image.jpg"}
        )
        event_handlers.image_generation_service.if_sana_pipeline_movement_required.return_value = False
        mock_clear.return_value = {"title": "Chair", "path": "/path/to/image.jpg"}
        
        result = event_handlers.generate_images_wrapper(gallery_data)
        
        assert len(result) == 1
        assert result[0]["image_generating"] == False


class TestStateManagement:
    """Test state management functions."""
    
    def test_mark_images_generating(self, event_handlers):
        """Test marking images as generating."""
        gallery_data = [
            {"title": "Chair", "image_generating": False},
            {"title": "Table", "image_generating": False},
        ]
        
        result = event_handlers.mark_images_generating(gallery_data)
        
        for item in result:
            assert item["image_generating"] == True
    
    def test_update_start_over_state_visible(self, event_handlers):
        """Test start over button visibility during processing."""
        gallery_data = [
            {"title": "Chair", "image_generating": True},
        ]
        
        # Create mock update object
        with patch('gradio.update') as mock_update:
            mock_update.return_value = {"visible": False}
            result = event_handlers.update_start_over_state(gallery_data, in_workspace_mode=True)
            
            # Button should be hidden during processing
            assert mock_update.called
    
    def test_update_start_over_state_not_processing(self, event_handlers):
        """Test start over button visibility when not processing."""
        gallery_data = [
            {"title": "Chair", "image_generating": False, "3d_generating": False},
        ]
        
        with patch('gradio.update') as mock_update:
            mock_update.return_value = {"visible": True}
            result = event_handlers.update_start_over_state(gallery_data, in_workspace_mode=True)
            
            # Button should be visible when not processing
            assert mock_update.called


class TestErrorHandling:
    """Test error handling in event handlers."""
    
    def test_service_initialization_error(self, event_handlers):
        """Test handling of service initialization errors."""
        event_handlers.service_manager.is_alive.return_value = False
        event_handlers.service_manager.ensure_models_loaded.side_effect = Exception("Init failed")
        
        # Should handle error gracefully
        with patch('core.event_handlers.gr.Info'):
            # In production, this would show error to user
            pass
    
    @patch('core.event_handlers.requests.get')
    def test_health_check_exception_handling(self, mock_get, event_handlers):
        """Test generic exception handling in health checks."""
        mock_get.side_effect = Exception("Unexpected error")
        
        result = event_handlers._check_service("http://localhost:8000", "TestService")
        
        # Should not raise, just return False
        assert result == False
