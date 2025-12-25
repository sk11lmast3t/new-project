"""
Event Handlers Module - Business logic for UI events.

This module contains all Gradio event handlers and callbacks,
keeping the logic separate from the UI definition.
"""

import gradio as gr
import time
import requests
import logging
from core.config import settings as config
from core.utils import (
    clear_image_generation_failure_flags,
)
from core.validation import RequestValidator, ValidationError
from components.chat_interface import handle_scene_description
from components.blender_export import update_export_section

logger = logging.getLogger(__name__)


class EventHandlers:
    """Centralized event handlers for the UI."""
    
    def __init__(self, service_manager, agent_service, image_generation_service, model_3d_service):
        self.service_manager = service_manager
        self.agent_service = agent_service
        self.image_generation_service = image_generation_service
        self.model_3d_service = model_3d_service
    
    def process_scene_description(self, scene_description, gallery_data):
        """Process scene description input with validation."""
        try:
            # Validate input
            validated = RequestValidator.validate_scene_input(scene_description, gallery_data)
            scene_description = validated["scene_description"]
            gallery_data = validated["gallery_data"]
        except ValidationError as e:
            logger.warning(f"Input validation failed: {e}")
            tip_html = f"""<div class='tip-message'><span class='tip-icon'>⚠️</span><span class='tip-text'>{str(e)}</span></div>"""
            return "", gallery_data, tip_html, True
        
        message, new_gallery_data, tip_html, show_tip = handle_scene_description(
            scene_description, self.agent_service, gallery_data, None
        )
        
        if show_tip:
            return "", gallery_data, tip_html, True
        
        self.agent_service.clear_memory()
        return message, new_gallery_data, "", False
    
    def handle_scene_input(self, scene_description, gallery_data):
        """Handle scene input with lazy loading of models."""
        # Lazy Loading Guard
        if not self.service_manager.is_alive():
            logger.info("Initializing AI Runtime...")
            gr.Info("Initializing AI Runtime... This may take a moment.")
            self.service_manager.ensure_models_loaded()
            
            # Wait for readiness with timeout
            retries = 0
            max_retries = 30
            while not self.service_manager.is_alive() and retries < max_retries:
                time.sleep(1)
                retries += 1
            
            if retries >= max_retries:
                logger.error("Services failed to start after maximum retries")
                return "", gallery_data, gr.update(value="Error: Services failed to initialize", visible=True)

        message, new_gallery_data, tip_html, show_tip = self.process_scene_description(scene_description, gallery_data)
        if not show_tip:
            return message, new_gallery_data, gr.update(value="", visible=False)
        else:
            return "", gallery_data, gr.update(value=tip_html, visible=True)
    
    def check_services_health(self, current_counter, in_workspace_mode):
        """
        Health check for services with robust error handling.
        Returns status indicators and system state.
        """
        # Browser Refresh Detection: Return to landing page gracefully
        if in_workspace_mode and current_counter == 0:
            logger.info("Browser refresh detected. Initiating graceful service restart.")
            try:
                self.service_manager.stop_all()
            except Exception as e:
                logger.error(f"Error stopping services during refresh: {e}")
            # Return to landing page
            return (
                gr.update(visible=False),  # spinner
                gr.update(elem_classes=["main-content", "landing"]),  # main_col
                gr.update(visible=True),  # chat_section
                gr.update(value=""),  # status
                gr.update(visible=False),  # refresh_btn
                gr.update(active=True),  # timer
            )

        # Health checks with timeout and error handling
        llm_ready = self._check_service(config.AGENT_BASE_URL, "LLM")
        trellis_ready = self._check_service(config.TRELLIS_BASE_URL, "Trellis")
        
        # Status indicator HTML
        llm_color = "#16be16" if llm_ready else "#f59e0b"
        trellis_color = "#16be16" if trellis_ready else "#f59e0b"
        status_html = (
            f"<div class='status-section'>"
            f"<span style='color:{llm_color}'>LLM: {'Ready' if llm_ready else 'Unloaded'}</span> | "
            f"<span style='color:{trellis_color}'>Trellis: {'Ready' if trellis_ready else 'Unloaded'}</span>"
            f"</div>"
        )
        
        both_ready = llm_ready and trellis_ready
        show_spinner = not both_ready and not in_workspace_mode
        show_chat = both_ready and not in_workspace_mode
        timer_active = not in_workspace_mode
        
        return (
            gr.update(visible=show_spinner),  # spinner
            gr.update(elem_classes=["main-content", "landing" if not show_chat else ""]),  # main_col
            gr.update(visible=show_chat),  # chat_section
            gr.update(value=status_html),  # status
            gr.update(visible=True),  # refresh_btn
            gr.update(active=timer_active),  # timer
        )
    
    @staticmethod
    def _check_service(base_url, service_name, timeout=1.0):
        """
        Check if a service is ready via health endpoint.
        Returns True if service is ready, False otherwise.
        """
        try:
            response = requests.get(f"{base_url}/health/ready", timeout=timeout)
            is_ready = response.status_code == 200
            if not is_ready:
                logger.debug(f"{service_name} health check returned status {response.status_code}")
            return is_ready
        except requests.exceptions.Timeout:
            logger.debug(f"{service_name} health check timed out")
            return False
        except requests.exceptions.ConnectionError:
            logger.debug(f"{service_name} health check connection failed")
            return False
        except Exception as e:
            logger.debug(f"{service_name} health check failed: {e}")
            return False
    
    def stop_llm_wrapper(self):
        """Wrapper for stopping LLM service."""
        try:
            self.service_manager.stop_llm_container()
        except Exception as e:
            logger.error(f"Error stopping LLM: {e}")
    
    def generate_images_wrapper(self, gallery_data):
        """Generate images for all objects in gallery."""
        if not gallery_data:
            return gallery_data
        
        try:
            success, msg, generated_images = self.image_generation_service.generate_images_for_objects(
                gallery_data, config.GENERATED_IMAGES_DIR
            )
            
            if self.image_generation_service.if_sana_pipeline_movement_required():
                self.image_generation_service.move_sana_pipeline_to_cpu()
            
            updated_data = []
            for obj in gallery_data:
                new_obj = obj.copy()
                if success and generated_images and new_obj.get("title") in generated_images:
                    new_obj["path"] = generated_images[new_obj["title"]]
                    new_obj = clear_image_generation_failure_flags(new_obj)
                if "image_generating" in new_obj:
                    new_obj["image_generating"] = False
                updated_data.append(new_obj)
            
            return updated_data
        except Exception as e:
            logger.error(f"Error generating images: {e}")
            return gallery_data
    
    @staticmethod
    def mark_images_generating(gallery_data):
        """Mark all images as generating."""
        if not gallery_data:
            return gallery_data
        for obj in gallery_data:
            obj["image_generating"] = True
        return gallery_data
    
    @staticmethod
    def update_start_over_state(gallery_data, in_workspace_mode):
        """Update visibility of 'start over' button."""
        if not in_workspace_mode or not gallery_data:
            return gr.update(visible=False)
        any_processing = any(obj.get("image_generating") or obj.get("3d_generating") for obj in gallery_data)
        return gr.update(visible=not any_processing)
