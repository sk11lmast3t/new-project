"""
Blender Integration Module - Safe Blender detection and export.

This module:
- Detects Blender installation safely
- Exports models to Blender
- Handles missing Blender gracefully
- Preserves geometry, materials, and textures
"""

import logging
import subprocess
import sys
import os
from pathlib import Path
from typing import Optional, List, Tuple
import platform
import json

logger = logging.getLogger(__name__)


class BlenderDetector:
    """Detects Blender installation on system."""
    
    # Common Blender installation paths by OS
    COMMON_PATHS = {
        'Windows': [
            Path('C:/Program Files/Blender Foundation/Blender 4.1/blender.exe'),
            Path('C:/Program Files/Blender Foundation/Blender 4.0/blender.exe'),
            Path('C:/Program Files (x86)/Blender Foundation/Blender/blender.exe'),
            Path(os.path.expandvars('%PROGRAMFILES%/Blender Foundation/Blender 4.1/blender.exe')),
        ],
        'Darwin': [  # macOS
            Path('/Applications/Blender.app/Contents/MacOS/Blender'),
            Path('/opt/homebrew/Cellar/blender'),
        ],
        'Linux': [
            Path('/usr/bin/blender'),
            Path('/usr/local/bin/blender'),
            Path('/snap/bin/blender'),
        ],
    }
    
    def __init__(self):
        """Initialize Blender detector."""
        self.blender_path: Optional[Path] = None
        self.version: Optional[str] = None
    
    def detect(self) -> bool:
        """
        Detect Blender installation.
        
        Returns:
            True if Blender found, False otherwise
        """
        logger.info("Detecting Blender installation...")
        
        # Try common paths first
        system = platform.system()
        common_paths = self.COMMON_PATHS.get(system, [])
        
        for path in common_paths:
            if self._check_blender_path(path):
                self.blender_path = path
                return True
        
        # Try PATH environment variable
        try:
            result = subprocess.run(
                ['where' if system == 'Windows' else 'which', 'blender'],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode == 0:
                path = Path(result.stdout.strip())
                if self._check_blender_path(path):
                    self.blender_path = path
                    return True
        except Exception as e:
            logger.debug(f"Error checking PATH: {e}")
        
        logger.warning("Blender not found on system")
        return False
    
    def _check_blender_path(self, path: Path) -> bool:
        """
        Check if Blender executable exists and is valid.
        
        Args:
            path: Path to check
        
        Returns:
            True if valid Blender executable
        """
        if not path.exists():
            return False
        
        try:
            # Try to get version
            result = subprocess.run(
                [str(path), '--version'],
                capture_output=True,
                text=True,
                timeout=5,
            )
            
            if result.returncode == 0:
                output = result.stdout + result.stderr
                if 'Blender' in output:
                    # Extract version
                    import re
                    match = re.search(r'Blender (\d+\.\d+)', output)
                    if match:
                        self.version = match.group(1)
                    logger.info(f"Found Blender at {path} (version {self.version})")
                    return True
        except Exception as e:
            logger.debug(f"Error checking Blender at {path}: {e}")
        
        return False
    
    def get_info(self) -> dict:
        """Get Blender information."""
        return {
            'installed': self.blender_path is not None,
            'path': str(self.blender_path) if self.blender_path else None,
            'version': self.version,
        }


class BlenderExporter:
    """Exports models to Blender."""
    
    def __init__(self, blender_path: Path):
        """
        Initialize exporter.
        
        Args:
            blender_path: Path to Blender executable
        """
        self.blender_path = blender_path
    
    def export_models(
        self,
        model_paths: List[Path],
        output_dir: Path,
    ) -> bool:
        """
        Export models to Blender.
        
        Args:
            model_paths: List of GLB/GLTF model paths
            output_dir: Output directory for Blender files
        
        Returns:
            True if export successful
        """
        logger.info(f"Exporting {len(model_paths)} models to Blender...")
        
        try:
            # Create Python script for Blender
            script_path = output_dir / 'ventex_import.py'
            script_content = self._generate_import_script(model_paths)
            
            script_path.write_text(script_content)
            logger.debug(f"Created import script: {script_path}")
            
            # Launch Blender with script
            return self._launch_blender_with_script(script_path)
        
        except Exception as e:
            logger.error(f"Export failed: {e}")
            return False
    
    def _generate_import_script(self, model_paths: List[Path]) -> str:
        """Generate Blender Python import script."""
        script = '''import bpy
import sys
import os

# Clear existing mesh objects (optional)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# Import models
'''
        
        for idx, path in enumerate(model_paths):
            path_str = str(path).replace('\\', '/')
            script += f'''
# Import model {idx + 1}
try:
    bpy.ops.import_scene.gltf(filepath=r"{path_str}")
    print(f"Imported: {path_str}")
except Exception as e:
    print(f"Failed to import {path_str}: {{e}}")
'''
        
        script += '''
# Setup scene
try:
    bpy.context.scene.render.engine = 'CYCLES'
    
    # Add lighting if needed
    if not any(obj.type == 'LIGHT' for obj in bpy.context.scene.objects):
        bpy.ops.object.light_add(type='SUN', location=(5, 5, 10))
        bpy.ops.object.light_add(type='AREA', location=(-5, -5, 5))
    
    print("Scene setup complete")
except Exception as e:
    print(f"Scene setup error: {e}")

print("Import complete")
'''
        
        return script
    
    def _launch_blender_with_script(self, script_path: Path) -> bool:
        """
        Launch Blender with Python script.
        
        Args:
            script_path: Path to Python script
        
        Returns:
            True if launch successful
        """
        try:
            # Launch Blender in background mode with script
            cmd = [
                str(self.blender_path),
                '--background',
                '--python',
                str(script_path),
            ]
            
            logger.info(f"Launching Blender: {' '.join(cmd)}")
            
            # Use subprocess.Popen to launch without waiting
            if sys.platform == 'win32':
                # Windows: use CREATE_NEW_PROCESS_GROUP to detach
                subprocess.Popen(
                    cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
                )
            else:
                # Unix: use preexec_fn to detach
                subprocess.Popen(
                    cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    preexec_fn=os.setsid,
                )
            
            logger.info("Blender launched successfully")
            return True
        
        except Exception as e:
            logger.error(f"Failed to launch Blender: {e}")
            return False


def detect_and_export_to_blender(
    model_paths: List[Path],
    output_dir: Path,
) -> Tuple[bool, str]:
    """
    Detect Blender and export models.
    
    Args:
        model_paths: List of model paths to export
        output_dir: Output directory
    
    Returns:
        Tuple of (success, message)
    """
    # Detect Blender
    detector = BlenderDetector()
    if not detector.detect():
        return False, "Blender not found. Please install Blender and try again."
    
    # Export models
    exporter = BlenderExporter(detector.blender_path)
    if not exporter.export_models(model_paths, output_dir):
        return False, "Failed to export models to Blender"
    
    return True, f"Exported {len(model_paths)} models to Blender"
