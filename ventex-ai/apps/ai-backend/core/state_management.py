"""
State Management Module - Application state and utility functions.

This module manages application-level state and provides utility functions
for workspace transitions and asset management.
"""

import gradio as gr
import shutil
import os
import logging
from core.config import settings as config

logger = logging.getLogger(__name__)


class WorkspaceState:
    """Manages application workspace state."""
    
    def __init__(self):
        self.in_workspace_mode = False
    
    def enter_workspace(self):
        """Enter workspace mode (show gallery and options)."""
        self.in_workspace_mode = True
        logger.info("Entering workspace mode")
    
    def exit_workspace(self):
        """Exit workspace mode (return to landing page)."""
        self.in_workspace_mode = False
        logger.info("Exiting workspace mode")
    
    def is_active(self):
        """Check if workspace mode is active."""
        return self.in_workspace_mode


def delete_assets_dir():
    """Clean up generated assets directories."""
    dirs_to_clean = [config.GENERATED_IMAGES_DIR, config.MODELS_DIR]
    
    for dir_path in dirs_to_clean:
        if os.path.exists(dir_path):
            try:
                shutil.rmtree(dir_path)
                logger.debug(f"Cleaned directory: {dir_path}")
            except Exception as e:
                logger.error(f"Error deleting {dir_path}: {e}")


def reveal_workspace(gallery_data, current_counter, workspace_state):
    """
    Transition from landing page to workspace.
    Shows gallery and hides chat input.
    """
    if not gallery_data:
        return gr.update(visible=False), gr.update(elem_classes=["main-content", "landing"]), gr.update(visible=True), False, current_counter
    
    workspace_state.enter_workspace()
    return gr.update(visible=True), gr.update(elem_classes=["main-content"]), gr.update(visible=False), current_counter + 1


def go_to_first_screen(image_generation_service, service_manager, workspace_state):
    """
    Transition from workspace back to landing page.
    Cleans up resources and resets state.
    """
    workspace_state.exit_workspace()
    
    try:
        image_generation_service.cleanup_sana_pipeline()
    except Exception as e:
        logger.error(f"Error cleaning up SANA pipeline: {e}")
    
    # Return UI to landing page state
    return (
        gr.update(visible=False),  # workspace_section
        gr.update(elem_classes=["main-content", "landing"]),  # main_col
        gr.update(visible=True),  # chat_section
        gr.update(value=""),  # chat_input
        gr.update(value="", visible=False),  # export_status
        gr.update(visible=False),  # right_panel
        gr.update(active=True),  # health_timer
    )


def build_event_chain(
    send_btn,
    event_handlers,
    chat_components,
    gallery_components,
    workspace_section,
    main_col,
    export_components,
    start_over_btn,
    workspace_state,
):
    """
    Build the event chain for scene submission.
    
    This chains multiple events together:
    1. Scene input validation
    2. LLM processing
    3. Gallery update
    4. Workspace reveal
    5. Image generation
    6. Export update
    """
    send_btn.click(
        event_handlers.handle_scene_input,
        [chat_components["input"], gallery_components["data"]],
        [chat_components["input"], gallery_components["data"], chat_components["tip"]],
    ).then(
        gallery_components["shift_card_ui"],
        [gallery_components["data"]],
        gallery_components["get_all_card_outputs"](),
    ).then(
        reveal_workspace,
        [gallery_components["data"], gallery_components["session_counter"], workspace_state],
        [workspace_section, main_col, chat_components["section"], gallery_components["session_counter"]],
    ).then(
        event_handlers.mark_images_generating,
        [gallery_components["data"]],
        [gallery_components["data"]],
    ).then(
        gallery_components["shift_card_ui"],
        [gallery_components["data"]],
        gallery_components["get_all_card_outputs"](),
    ).then(
        event_handlers.update_start_over_state,
        [gallery_components["data"], workspace_state],
        [start_over_btn],
    ).then(
        event_handlers.stop_llm_wrapper,
        None,
        None,
    ).then(
        event_handlers.generate_images_wrapper,
        [gallery_components["data"]],
        [gallery_components["data"]],
    ).then(
        gallery_components["shift_card_ui"],
        [gallery_components["data"]],
        gallery_components["get_all_card_outputs"](),
    ).then(
        update_export_section,
        [gallery_components["data"]],
        [
            export_components["count_display"],
            export_components["thumbnails_container"],
            export_components["export_btn"],
            export_components["placeholder"],
            export_components["export_content_active"],
        ],
    ).then(
        event_handlers.update_start_over_state,
        [gallery_components["data"], workspace_state],
        [start_over_btn],
    )
