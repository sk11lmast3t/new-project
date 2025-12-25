"""
Main Gradio UI Server Module.

This module orchestrates the UI by composing:
- UI Layout (component definitions)
- Event Handlers (business logic)
- State Management (application state)
"""

import gradio as gr
import logging
from core.config import settings as config
from core.ui_layout import (
    load_custom_css,
    create_header_section,
    create_spinner,
    create_main_content_area,
    create_modal_components,
    create_status_panel_area,
)
from core.event_handlers import EventHandlers
from core.state_management import WorkspaceState, delete_assets_dir, reveal_workspace, go_to_first_screen, build_event_chain

# Component imports (modal interactions, etc.)
from components.blender_export import open_export_modal, close_export_modal
from components.modal import open_image_settings, close_modal, open_start_over_confirmation, close_start_over_confirmation
from components.image_card import create_refresh_handler, create_3d_generation_handler, create_convert_all_3d_handler

from services.agent_service import AgentService
from services.image_generation_service import ImageGenerationService
from services.model_3d_service import Model3DService

logger = logging.getLogger(__name__)

def create_ui(service_manager, enable_status_panel=False):
    """
    Create the Gradio UI by composing layout, state, and event handlers.
    
    Args:
        service_manager: ServiceManager instance for LLM/Trellis lifecycle
        enable_status_panel: Whether to show right-side status panel
    
    Returns:
        Gradio Blocks app
    """
    # Initialize services
    agent_service = AgentService()
    image_generation_service = ImageGenerationService()
    model_3d_service = Model3DService()
    
    # Initialize state
    workspace_state = WorkspaceState()
    
    # Clean up previous assets
    delete_assets_dir()
    
    # Load resources
    custom_css = load_custom_css()
    
    # Create event handlers with dependency injection
    event_handlers = EventHandlers(
        service_manager,
        agent_service,
        image_generation_service,
        model_3d_service,
    )
    
    with gr.Blocks(title="3D-Object-Generator") as app:
        gr.HTML(f"<style>{custom_css}</style>")
        
        # ========== HEADER ==========
        llm_status, refresh_status_btn, toggle_btn = create_header_section()
        
        # ========== SPINNER ==========
        llm_spinner = create_spinner()
        
        # ========== MAIN CONTENT ==========
        with gr.Row(elem_classes=["content-row"]):
            # Left side: Chat + Workspace + Modals
            main_col, workspace_section, chat_components, gallery_components, export_components, export_status, start_over_btn = create_main_content_area()
            
            # Right side: Status panel (optional)
            right_panel, status_components = create_status_panel_area(enable_status_panel)
        
        # ========== MODALS ==========
        modal_components = create_modal_components()
        overlay = gr.HTML("<div id='modal-overlay' style='display:none; position:fixed; top:0; left:0; width:100vw; height:100vh; background:rgba(0,0,0,0.4); z-index:999;'></div>")
        
        # ========== STATE & TIMER ==========
        session_transition_counter = gr.State(0)
        health_timer = gr.Timer(5, active=True)
        
        # ========== EVENT HANDLERS ==========
        
        # Health check timer
        health_timer.tick(
            lambda current_counter: event_handlers.check_services_health(current_counter, workspace_state.is_active()),
            inputs=[session_transition_counter],
            outputs=[llm_spinner, main_col, chat_components["section"], llm_status, refresh_status_btn, health_timer],
        )
        
        refresh_status_btn.click(
            lambda current_counter: event_handlers.check_services_health(current_counter, workspace_state.is_active()),
            inputs=[session_transition_counter],
            outputs=[llm_spinner, main_col, chat_components["section"], llm_status, refresh_status_btn, health_timer],
        )
        
        # Main scene submission chain
        build_event_chain(
            chat_components["send_btn"],
            event_handlers,
            chat_components,
            gallery_components,
            workspace_section,
            main_col,
            export_components,
            start_over_btn,
            workspace_state,
        )
        
        # Start over confirmation flow
        start_over_btn.click(
            lambda: open_start_over_confirmation(), None, [overlay]
        ).then(
            lambda: gr.update(visible=True), None, [modal_components["confirmation_modal"]]
        )
        
        modal_components["confirmation_cancel_btn"].click(
            lambda: close_start_over_confirmation(), None, [overlay]
        ).then(
            lambda: gr.update(visible=False), None, [modal_components["confirmation_modal"]]
        )
        
        modal_components["confirmation_confirm_btn"].click(
            lambda: close_start_over_confirmation(), None, [overlay]
        ).then(
            lambda: gr.update(visible=False), None, [modal_components["confirmation_modal"]]
        ).then(
            lambda _: [], [gallery_components["data"]], [gallery_components["data"]]
        ).then(
            lambda: go_to_first_screen(image_generation_service, service_manager, workspace_state),
            None,
            [workspace_section, main_col, chat_components["section"], chat_components["input"], export_status, right_panel, health_timer],
        )
        
        return app
