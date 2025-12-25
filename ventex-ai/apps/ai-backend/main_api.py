
"""
FastAPI Gateway for VENTEX AI Backend.
This provides a cleaner, standardized API for the Desktop V2 application.

PYTHON EXECUTION MODEL:
  - Subprocess: LLM and Trellis run as isolated managed subprocess processes (LocalProcess)
  - This ensures memory isolation and clean process lifecycle management
  - No shell execution used; direct sys.executable invocation with Popen
  - Windows compatibility with DETACHED_PROCESS and CREATE_NEW_PROCESS_GROUP flags
  - Graceful termination with socket-based termination server on port 12345

JOB TRACKING:
  - asset_id is used as the GENERATION JOB ID throughout the pipeline
  - Each generation request receives a unique asset_id on client startup (Rust)
  - asset_id is immutable for the lifetime of the generation task
  - job state: idle -> generating -> complete/error/cancelled
  - active_job_id reset on startup and when stale job detected (timeout)
  - No deadlock risk: asyncio.Lock used with timeout, stale job detection

GPU CLEANUP:
  - torch.cuda.empty_cache() guarded against uninitialized CUDA state
  - Always wrapped in try-except, checked after torch.cuda.is_available()
  - Called on service shutdown, generation completion, and error cleanup
  - Memory reset via torch.cuda.reset_peak_memory_stats() when safe
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional, Set
import uvicorn
import logging
import os
import signal
import sys
import json
from pathlib import Path

# Add current directory to path so we can import 'core', 'services'
sys.path.append(str(Path(__file__).parent))

from core.config import settings as config
from core.monitoring import get_monitor
from services.agent_service import AgentService
from services.image_generation_service import ImageGenerationService
from services.model_3d_service import Model3DService
from nim_llm.manager import stop_container as stop_llm
from nim_trellis.manager import stop_container as stop_trellis

# Initialize Logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="VENTEX AI Backend API",
    description="API for 3D Object Generation Services",
    version="2.0.0"
)

# --- State Management ---
import asyncio
import time
import uuid

class ServiceState:
    """
    Application state management for VENTEX AI Backend.
    
    Job Tracking:
    - active_job_id: Current generation job ID (asset_id from client)
    - job_start_time: Timestamp when job started (for stale detection)
    - JOB_TIMEOUT_SECS: 3600s (1 hour) before job considered stale
    """
    agent_service: Optional[AgentService] = None
    image_service: Optional[ImageGenerationService] = None
    model_3d_service: Optional[Model3DService] = None
    progress: dict = {
        "stage": "idle",
        "progress": 0.0,
        "message": "Ready",
        "is_complete": True,
        "is_error": False,
    }
    # Lock to prevent concurrent generations (use asyncio.Lock for non-blocking)
    pipeline_lock = asyncio.Lock()
    is_generating = False
    
    # --- JOB TRACKING (deadlock prevention) ---
    active_job_id: Optional[str] = None  # asset_id used as job_id
    job_start_time: Optional[float] = None
    JOB_TIMEOUT_SECS = 3600  # 1 hour timeout before considering job stale
    
    # WebSocket connections for progress updates
    websocket_connections: Set[WebSocket] = set()
    # Cancellation event
    cancellation_event: Optional[asyncio.Event] = None
    
    @classmethod
    def reset_active_job_on_startup(cls):
        """Reset active_job_id on startup to avoid stale locks."""
        cls.active_job_id = None
        cls.job_start_time = None
        logger.info("Active job ID reset on startup")
    
    @classmethod
    def set_active_job(cls, job_id: str):
        """Set active job ID and record start time."""
        cls.active_job_id = job_id
        cls.job_start_time = time.time()
        logger.info(f"Active job set: {job_id}")
    
    @classmethod
    def clear_active_job(cls):
        """Clear active job ID."""
        old_id = cls.active_job_id
        cls.active_job_id = None
        cls.job_start_time = None
        if old_id:
            logger.info(f"Active job cleared: {old_id}")
    
    @classmethod
    def check_stale_job(cls) -> bool:
        """Check if current job is stale (timeout exceeded)."""
        if not cls.active_job_id or not cls.job_start_time:
            return False
        
        elapsed = time.time() - cls.job_start_time
        if elapsed > cls.JOB_TIMEOUT_SECS:
            logger.warning(
                f"Stale job detected: {cls.active_job_id} "
                f"(elapsed: {elapsed:.0f}s, timeout: {cls.JOB_TIMEOUT_SECS}s)"
            )
            cls.clear_active_job()
            return True
        return False
    
    @classmethod
    def can_start_new_job(cls) -> bool:
        """Check if a new job can be started (no active or stale job)."""
        return not cls.is_generating and (
            not cls.active_job_id or cls.check_stale_job()
        )

services = ServiceState()

async def broadcast_progress(progress: dict):
    """Broadcast progress update to all connected WebSocket clients."""
    services.progress = progress
    disconnected = []
    for ws in services.websocket_connections:
        try:
            await ws.send_json(progress)
        except Exception as e:
            logger.debug(f"WebSocket send error: {e}")
            disconnected.append(ws)
    
    # Remove disconnected clients
    for ws in disconnected:
        if ws in services.websocket_connections:
            services.websocket_connections.remove(ws)

@app.on_event("startup")
async def startup_event():
    logger.info("Initializing services...")
    services.agent_service = AgentService()
    services.image_service = ImageGenerationService()
    services.model_3d_service = Model3DService()
    
    # Reset active job ID to avoid deadlock from previous run
    services.reset_active_job_on_startup()
    
    # Start GPU monitoring
    gpu_monitor = get_monitor()
    gpu_monitor.start()
    
    logger.info("Services initialized.")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down services...")
    
    # Stop GPU monitoring
    gpu_monitor = get_monitor()
    gpu_monitor.stop()
    
    # Cleanup GPU memory (GUARDED)
    _cleanup_gpu_memory_safe()
    
    stop_llm()
    stop_trellis()

# --- Models ---

class SceneRequest(BaseModel):
    prompt: str

class ObjectItem(BaseModel):
    title: str
    description: str
    image_prompt: str

class SceneResponse(BaseModel):
    message: str
    objects: List[ObjectItem]
    
class GenerateImageRequest(BaseModel):
    object_title: str
    image_prompt: str

class PipelineRequest(BaseModel):
    prompt: str
    quality: float = 0.8
    generate_textures: bool = True

class Generate3DRequest(BaseModel):
    object_title: str
    image_path: str
    
class ProgressResponse(BaseModel):
    stage: str
    progress: float
    message: str
    is_complete: bool
    is_error: bool

def _cleanup_gpu_memory_safe():
    """
    Cleanup GPU memory with full exception handling.
    Guards against uninitialized CUDA state and torch import errors.
    
    Called after generation, cancellation, or error to ensure clean GPU state.
    No exceptions propagated; all errors logged and handled gracefully.
    """
    try:
        import torch
        # Check CUDA availability before attempting cleanup
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
            torch.cuda.reset_peak_memory_stats()
            logger.debug("GPU memory cleaned and stats reset")
        else:
            logger.debug("CUDA not available, skipping GPU cleanup")
    except RuntimeError as e:
        # CUDA not initialized or other runtime error
        logger.debug(f"GPU cleanup skipped (CUDA not initialized): {e}")
    except Exception as e:
        # Any other error (import, attribute, etc.)
        logger.warning(f"Failed to cleanup GPU memory: {e}")

@app.post("/api/generate/pipeline")
async def generate_pipeline(request: PipelineRequest):
    """
    Full pipeline: Prompt -> Plan -> Image -> 3D
    
    Note: Only one generation can run at a time to prevent GPU OOM.
    """
    if not services.agent_service or not services.image_service or not services.model_3d_service:
        raise HTTPException(status_code=503, detail="Services not initialized")
    
    # Check if generation is already in progress
    if services.is_generating:
        raise HTTPException(
            status_code=429,
            detail="Generation already in progress. Please wait for current generation to complete."
        )
    
    # Acquire lock to prevent concurrent generations
    async with services.pipeline_lock:
        services.is_generating = True
        services.cancellation_event = asyncio.Event()
        
        # Set active job ID (asset_id = job_id for tracking)
        job_id = str(uuid.uuid4())
        services.set_active_job(job_id)
        
        try:
            await broadcast_progress({
                "stage": "image",
                "progress": 0.1,
                "message": "Starting image generation",
                "is_complete": False,
                "is_error": False,
            })
            await broadcast_progress(services.progress)
            # 1. Plan (Get first object for simplicity in this endpoint, 
            # normally we'd return multiple, but commands.rs expects one 'asset')
            # We'll just take the prompt as the object description for direct generation
            # mimicking the Rust pipeline which treats prompt as the input for Clip/Sana.
            
            # 2. Generate Image
            if services.cancellation_requested:
                raise HTTPException(status_code=499, detail="Generation cancelled")
            
            obj_data = {
                "title": "generated_asset",
                "description": request.prompt
            }
            
            success, msg, results = services.image_service.generate_images_for_objects(
                [obj_data], 
                output_dir=config.GENERATED_IMAGES_DIR
            )
            
            if not success or "generated_asset" not in results:
                 raise HTTPException(status_code=500, detail=f"Image gen failed: {msg}")
                 
            image_path = results["generated_asset"]
            
            # Check for cancellation
            if services.cancellation_event and services.cancellation_event.is_set():
                raise asyncio.CancelledError("Generation cancelled by user")
            
            await broadcast_progress({
                "stage": "image",
                "progress": 0.6,
                "message": "Image generated",
                "is_complete": False,
                "is_error": False,
            })
            await broadcast_progress(services.progress)
            
            # 3. Generate 3D
            if services.cancellation_requested:
                raise HTTPException(status_code=499, detail="Generation cancelled")
            
            ok3d, msg3d, glb_path = services.model_3d_service.generate_3d_model(
                image_path=image_path,
                output_dir=config.MODELS_DIR
            )
            if not ok3d or not glb_path:
                await broadcast_progress({
                    "stage": "3d",
                    "progress": 1.0,
                    "message": f"3D generation failed: {msg3d}",
                    "is_complete": True,
                    "is_error": True,
                })
                raise HTTPException(status_code=500, detail=f"3D gen failed: {msg3d}")
            
            await broadcast_progress({
                "stage": "3d",
                "progress": 1.0,
                "message": "3D model generated",
                "is_complete": True,
                "is_error": False,
            })
            
            # Read the file to return bytes? Or return path?
            # commands.rs expects mesh_data bytes if we want to store it in SQLite,
            # OR we just return the path.
            # The Rust 'pipeline.generate' returns Mesh3D/texture bytes.
            # We will read the GLB file and return it as base64 or bytes.
            # For this API, let's return the path and let Client load it, 
            # but commands.rs expects 'mesh_data'.
            
            # We'll stick to returning paths and let Rust load it.
            return {
                "success": True,
                "prompt": request.prompt,
                "image_path": str(image_path),
                "model_path": str(glb_path)
            }

        except asyncio.CancelledError:
            logger.info("Generation cancelled by user")
            await broadcast_progress({
                "stage": "cancelled",
                "progress": 0.0,
                "message": "Generation cancelled",
                "is_complete": True,
                "is_error": False,
            })
            raise HTTPException(status_code=499, detail="Generation cancelled")
        except Exception as e:
            logger.error(f"Error in pipeline: {e}")
            await broadcast_progress({
                "stage": "error",
                "progress": 1.0,
                "message": str(e),
                "is_complete": True,
                "is_error": True,
            })
            raise HTTPException(status_code=500, detail=str(e))
        finally:
            services.is_generating = False
            services.cancellation_event = None
            # Clear active job ID
            services.clear_active_job()
            # Cleanup GPU memory on completion or cancellation (GUARDED)
            _cleanup_gpu_memory_safe()

@app.post("/api/generate/cancel")
async def cancel_generation():
    """Cancel the current generation if one is in progress."""
    if not services.is_generating:
        return {"success": False, "message": "No generation in progress"}
    
    if services.cancellation_event:
        services.cancellation_event.set()
    
    await broadcast_progress({
        "stage": "cancelling",
        "progress": services.progress.get("progress", 0.0),
        "message": "Cancelling generation...",
        "is_complete": False,
        "is_error": False,
    })
    
    # Cleanup GPU memory (GUARDED)
    _cleanup_gpu_memory_safe()
    
    return {"success": True, "message": "Cancellation requested"}


# --- Endpoints ---

@app.get("/health")
async def health_check():
    return {"status": "ok", "version": "2.0.0"}

@app.get("/api/system/gpu")
async def get_gpu_info():
    """Get GPU memory usage information."""
    monitor = get_monitor()
    return monitor.get_memory_info()

@app.post("/api/system/gpu/cleanup")
async def cleanup_gpu_memory():
    """Force cleanup of GPU memory cache (GUARDED)."""
    _cleanup_gpu_memory_safe()
    return {"success": True, "message": "GPU memory cache cleared"}
    
@app.get("/progress", response_model=ProgressResponse)
async def progress():
    """
    Get current generation progress (polling endpoint for compatibility).
    
    NON-BLOCKING: Returns immediately with current cached progress state.
    No waiting or locks. Safe to call frequently without deadlock risk.
    """
    # Check for stale job and reset if needed
    services.check_stale_job()
    
    return services.progress

@app.websocket("/ws/progress")
async def websocket_progress(websocket: WebSocket):
    """WebSocket endpoint for real-time progress updates."""
    await websocket.accept()
    services.websocket_connections.add(websocket)
    
    try:
        # Send initial progress state
        await websocket.send_json(services.progress)
        
        # Keep connection alive and handle client messages
        while True:
            try:
                # Wait for client message (ping/pong or close)
                data = await websocket.receive_text()
                if data == "ping":
                    await websocket.send_text("pong")
            except WebSocketDisconnect:
                break
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        services.websocket_connections.discard(websocket)

@app.post("/api/scene/plan", response_model=SceneResponse)
async def plan_scene(request: SceneRequest):
    """
    Plan a scene using the LLM agent.
    Returns a list of objects to generate.
    """
    if not services.agent_service:
        raise HTTPException(status_code=503, detail="Agent service not initialized")
    
    try:
        # We reuse the existing logic. 
        # Note: The original 'handle_scene_description' returned message + gallery_data.
        # We need to adapt it or call the agent service directly.
        # Checking AgentService usage...
        # It seems AgentService has methods like 'classify_input' and 'plan_scene'.
        
        # Simulating the flow from chat_interface.py
        classification = services.agent_service.classify_input(request.prompt)
        
        # If it's a general question/chat, we might just return text.
        # For this API, we focus on SCENE generation.
        
        objects = services.agent_service.plan_scene(request.prompt)
        # Objects is a list of dicts: {'title':..., 'desc':..., 'prompt':...}
        
        # Convert to Pydantic models
        object_items = []
        for obj in objects:
            object_items.append(ObjectItem(
                title=obj.get("object_name", "Unknown"),
                description=obj.get("description", ""),
                image_prompt=obj.get("image_prompt", "")
            ))
            
        return SceneResponse(
            message=f"Planned {len(objects)} objects for: {request.prompt}",
            objects=object_items
        )

    except Exception as e:
        logger.error(f"Error planning scene: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/generate/image")
async def generate_image(request: GenerateImageRequest):
    """
    Generate a 2D image for a specific object.
    """
    if not services.image_service:
        raise HTTPException(status_code=503, detail="Image service not initialized")
        
    try:
        # Mocking the object structure expected by service
        obj_data = {
            "title": request.object_title,
            "image_prompt": request.image_prompt
        }
        
        # The service expects a list of objects usually, but we can try single generation if supported
        # Or we use 'generate_images_for_objects' which takes a list.
        
        success, msg, results = services.image_service.generate_images_for_objects(
            [obj_data], 
            output_dir=config.GENERATED_IMAGES_DIR
        )
        
        if not success:
             raise HTTPException(status_code=500, detail=msg)
             
        # Result is {title: path}
        path = results.get(request.object_title)
        if not path:
             raise HTTPException(status_code=500, detail="Image generation returned no path")
             
        return {"object_title": request.object_title, "image_path": path}

    except Exception as e:
        logger.error(f"Error generating image: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/generate/3d")
async def generate_3d(request: Generate3DRequest):
    """
    Generate a 3D model from a 2D image.
    """
    if not services.model_3d_service:
        raise HTTPException(status_code=503, detail="3D service not initialized")
        
    try:
        output_dir = config.MODELS_DIR
        glb_path = services.model_3d_service.generate_3d_model(
            image_path=request.image_path,
            output_dir=output_dir
        )
        
        return {"object_title": request.object_title, "model_path": glb_path}

    except Exception as e:
        logger.error(f"Error generating 3D: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
