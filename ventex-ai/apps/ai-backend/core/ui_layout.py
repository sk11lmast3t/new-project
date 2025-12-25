"""
UI Layout Module - Gradio component definitions and layout structure.

This module encapsulates all Gradio UI component creation and layout,
separating presentation from business logic.
"""

import gradio as gr
import os
import base64
import logging
from core.config import settings as config

logger = logging.getLogger(__name__)


def load_custom_css():
    """Load custom CSS from file if it exists."""
    custom_css = ""
    if os.path.exists(config.CUSTOM_CSS_FILE):
        try:
            with open(config.CUSTOM_CSS_FILE) as f:
                custom_css = f.read()
        except Exception as e:
            logger.error(f"Failed to load custom CSS: {e}")
    return custom_css


def create_nvidia_header():
    """Create NVIDIA logo and branding header."""
    nvidia_html = """<div class='nvidia-logo-container'><span class='nvidia-text'>Chat-to-3D</span></div>"""
    
    if os.path.exists(config.NVIDIA_LOGO_FILE):
        try:
            with open(config.NVIDIA_LOGO_FILE, "rb") as image_file:
                encoded = base64.b64encode(image_file.read()).decode()
            nvidia_html = f"""<div class='nvidia-logo-container'> 
                    <img src='data:image/png;base64,{encoded}' alt='NVIDIA Logo' class='nvidia-logo' width='24' height='24'> 
                    <span class='nvidia-text'></span> 
                    </div>"""
        except Exception as e:
            logger.error(f"Failed to load NVIDIA logo: {e}")
    
    return nvidia_html


def create_header_section():
    """Create the header section with NVIDIA logo and status."""
    nvidia_html = create_nvidia_header()
    
    with gr.Row(elem_classes=["header-section"]):
        with gr.Column(scale=1):
            with gr.Row():
                gr.HTML(nvidia_html)
        with gr.Column(scale=1):
            with gr.Row(elem_classes=["status-row"]):
                llm_status = gr.HTML("<div><span class='status-text'></span></div>")
                refresh_status_btn = gr.Button("🔄", elem_classes=["refresh-status-btn"], size="sm", visible=False)
                toggle_btn = gr.Button(">", elem_classes=["toggle-status-btn"], size="sm")
    
    return llm_status, refresh_status_btn, toggle_btn


def create_spinner():
    """Create loading spinner overlay."""
    llm_spinner = gr.HTML(
        """
        <div class="llm-spinner-overlay">
            <div class="llm-spinner-content">
                <div class="llm-spinner-ring"></div>
                <div>
                    <div class="llm-spinner-title">Loading LLM and Trellis models</div>
                    <div class="llm-spinner-subtitle">This could take a few minutes...</div>
                </div>
            </div>
        </div>
        """,
        visible=True,
    )
    return llm_spinner


def create_main_content_area():
    """Create main content area with chat and workspace sections."""
    from components.chat_interface import create_chat_interface
    from components.image_gallery import create_image_gallery
    from components.blender_export import create_blender_export_section
    
    with gr.Column(scale=4, elem_classes=["main-content", "landing"]) as main_col:
        chat_components = create_chat_interface()
        chat_components["section"].visible = False
        
        with gr.Column(visible=False, elem_classes=["workspace-section"]) as workspace_section:
            with gr.Row():
                start_over_btn = gr.Button("← Start over with a new scene prompt", elem_classes=["start-over-btn"], size="sm")
            gallery_components = create_image_gallery()
            export_components = create_blender_export_section()

        export_status = gr.Textbox(label="Export Status", interactive=False, visible=False)
        
        return main_col, workspace_section, chat_components, gallery_components, export_components, export_status, start_over_btn


def create_modal_components():
    """Create all modal dialogs."""
    from components.modal import (
        create_modal, create_edit_modal, create_start_over_confirmation_modal
    )
    from components.blender_export import create_export_modal
    
    # Image settings modal
    settings_modal, modal_image_title, close_btn, modal_image, modal_3d, no_3d_message = create_modal()
    settings_modal.visible = False
    
    # Edit modal
    edit_modal, edit_title, edit_description, cancel_edit_btn, update_edit_btn = create_edit_modal()
    edit_modal.visible = False
    edit_current_index = gr.State(None)
    
    # Export modal
    export_modal, scene_folder_input, export_cancel_btn, export_save_btn = create_export_modal()
    export_modal.visible = False
    
    # Confirmation modal
    confirmation_modal, confirmation_cancel_btn, confirmation_confirm_btn = create_start_over_confirmation_modal()
    
    return {
        "settings_modal": settings_modal,
        "modal_image_title": modal_image_title,
        "close_btn": close_btn,
        "modal_image": modal_image,
        "modal_3d": modal_3d,
        "no_3d_message": no_3d_message,
        "edit_modal": edit_modal,
        "edit_title": edit_title,
        "edit_description": edit_description,
        "cancel_edit_btn": cancel_edit_btn,
        "update_edit_btn": update_edit_btn,
        "edit_current_index": edit_current_index,
        "export_modal": export_modal,
        "scene_folder_input": scene_folder_input,
        "export_cancel_btn": export_cancel_btn,
        "export_save_btn": export_save_btn,
        "confirmation_modal": confirmation_modal,
        "confirmation_cancel_btn": confirmation_cancel_btn,
        "confirmation_confirm_btn": confirmation_confirm_btn,
    }


def create_status_panel_area(enable_status_panel=False):
    """Create right side status panel."""
    if enable_status_panel:
        from components.status_panel import create_status_panel
        with gr.Column(scale=1, elem_classes=["right-panel"], visible=False) as right_panel:
            status_components = create_status_panel()
    else:
        with gr.Column(visible=False) as right_panel:
            status_components = {"close_btn": gr.Button(visible=False)}
    
    return right_panel, status_components
