"""
System Check Module - Pre-flight checks for installation and first run.

This module:
- Validates GPU availability
- Detects drivers
- Checks disk space
- Optionally detects Blender
- Provides clear failure explanations
"""

import logging
import os
import sys
import shutil
from pathlib import Path
from typing import Optional, Dict, List
import platform

logger = logging.getLogger(__name__)


class SystemCheckResult:
    """Result of a system check."""
    
    def __init__(self, name: str, passed: bool, message: str = "", details: Optional[Dict] = None):
        """
        Initialize check result.
        
        Args:
            name: Check name
            passed: Whether check passed
            message: Human-readable message
            details: Additional details
        """
        self.name = name
        self.passed = passed
        self.message = message
        self.details = details or {}
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            'name': self.name,
            'passed': self.passed,
            'message': self.message,
            'details': self.details,
        }


class SystemChecker:
    """Performs system checks."""
    
    # Minimum requirements
    MIN_DISK_SPACE_GB = 20
    MIN_RAM_GB = 8
    MIN_GPU_VRAM_GB = 6
    
    def __init__(self):
        """Initialize system checker."""
        self.results: List[SystemCheckResult] = []
    
    def run_all_checks(self) -> bool:
        """
        Run all system checks.
        
        Returns:
            True if all critical checks passed
        """
        logger.info("Running system checks...")
        
        self.results = []
        
        # Critical checks
        self._check_os()
        self._check_python()
        self._check_disk_space()
        self._check_ram()
        self._check_gpu()
        
        # Optional checks
        self._check_blender()
        
        # Log results
        for result in self.results:
            status = "✓" if result.passed else "✗"
            logger.info(f"{status} {result.name}: {result.message}")
        
        # Check if all critical checks passed
        critical_passed = all(
            r.passed for r in self.results
            if r.name in {'OS', 'Python', 'Disk Space', 'RAM', 'GPU'}
        )
        
        return critical_passed
    
    def _check_os(self) -> None:
        """Check operating system."""
        system = platform.system()
        
        if system == 'Windows':
            version = platform.release()
            result = SystemCheckResult(
                'OS',
                True,
                f"Windows {version}",
                {'system': system, 'version': version},
            )
        elif system == 'Darwin':
            version = platform.release()
            result = SystemCheckResult(
                'OS',
                True,
                f"macOS {version}",
                {'system': system, 'version': version},
            )
        elif system == 'Linux':
            version = platform.release()
            result = SystemCheckResult(
                'OS',
                True,
                f"Linux {version}",
                {'system': system, 'version': version},
            )
        else:
            result = SystemCheckResult(
                'OS',
                False,
                f"Unsupported OS: {system}",
                {'system': system},
            )
        
        self.results.append(result)
    
    def _check_python(self) -> None:
        """Check Python version."""
        version = sys.version_info
        version_str = f"{version.major}.{version.minor}.{version.micro}"
        
        if version.major >= 3 and version.minor >= 10:
            result = SystemCheckResult(
                'Python',
                True,
                f"Python {version_str}",
                {'version': version_str},
            )
        else:
            result = SystemCheckResult(
                'Python',
                False,
                f"Python {version_str} (requires 3.10+)",
                {'version': version_str, 'required': '3.10+'},
            )
        
        self.results.append(result)
    
    def _check_disk_space(self) -> None:
        """Check available disk space."""
        try:
            stat = shutil.disk_usage('/')
            available_gb = stat.free / (1024 ** 3)
            
            passed = available_gb >= self.MIN_DISK_SPACE_GB
            message = f"{available_gb:.1f} GB available"
            if not passed:
                message += f" (requires {self.MIN_DISK_SPACE_GB} GB)"
            
            result = SystemCheckResult(
                'Disk Space',
                passed,
                message,
                {'available_gb': available_gb, 'required_gb': self.MIN_DISK_SPACE_GB},
            )
        except Exception as e:
            result = SystemCheckResult(
                'Disk Space',
                False,
                f"Failed to check: {e}",
            )
        
        self.results.append(result)
    
    def _check_ram(self) -> None:
        """Check available RAM."""
        try:
            import psutil
            
            total_gb = psutil.virtual_memory().total / (1024 ** 3)
            available_gb = psutil.virtual_memory().available / (1024 ** 3)
            
            passed = available_gb >= self.MIN_RAM_GB
            message = f"{available_gb:.1f} GB available ({total_gb:.1f} GB total)"
            if not passed:
                message += f" (requires {self.MIN_RAM_GB} GB)"
            
            result = SystemCheckResult(
                'RAM',
                passed,
                message,
                {'available_gb': available_gb, 'total_gb': total_gb, 'required_gb': self.MIN_RAM_GB},
            )
        except ImportError:
            result = SystemCheckResult(
                'RAM',
                True,
                "psutil not available (skipped)",
            )
        except Exception as e:
            result = SystemCheckResult(
                'RAM',
                False,
                f"Failed to check: {e}",
            )
        
        self.results.append(result)
    
    def _check_gpu(self) -> None:
        """Check GPU availability."""
        try:
            import torch
            
            if torch.cuda.is_available():
                device_count = torch.cuda.device_count()
                device_name = torch.cuda.get_device_name(0)
                device_memory_gb = torch.cuda.get_device_properties(0).total_memory / (1024 ** 3)
                
                passed = device_memory_gb >= self.MIN_GPU_VRAM_GB
                message = f"{device_name} ({device_memory_gb:.1f} GB VRAM)"
                if not passed:
                    message += f" (requires {self.MIN_GPU_VRAM_GB} GB)"
                
                result = SystemCheckResult(
                    'GPU',
                    passed,
                    message,
                    {
                        'device_count': device_count,
                        'device_name': device_name,
                        'vram_gb': device_memory_gb,
                        'required_gb': self.MIN_GPU_VRAM_GB,
                    },
                )
            else:
                result = SystemCheckResult(
                    'GPU',
                    False,
                    "No CUDA-capable GPU found",
                    {'cuda_available': False},
                )
        except ImportError:
            result = SystemCheckResult(
                'GPU',
                False,
                "PyTorch not installed",
            )
        except Exception as e:
            result = SystemCheckResult(
                'GPU',
                False,
                f"Failed to check: {e}",
            )
        
        self.results.append(result)
    
    def _check_blender(self) -> None:
        """Check Blender installation (optional)."""
        try:
            from core.blender_integration import BlenderDetector
            
            detector = BlenderDetector()
            if detector.detect():
                result = SystemCheckResult(
                    'Blender',
                    True,
                    f"Found Blender {detector.version} at {detector.blender_path}",
                    {
                        'installed': True,
                        'version': detector.version,
                        'path': str(detector.blender_path),
                    },
                )
            else:
                result = SystemCheckResult(
                    'Blender',
                    True,  # Optional, so not a failure
                    "Not found (optional)",
                    {'installed': False},
                )
        except Exception as e:
            result = SystemCheckResult(
                'Blender',
                True,  # Optional, so not a failure
                f"Check failed: {e}",
            )
        
        self.results.append(result)
    
    def get_results(self) -> List[SystemCheckResult]:
        """Get check results."""
        return self.results.copy()
    
    def get_report(self) -> str:
        """Generate human-readable report."""
        report = "System Check Report\n"
        report += "=" * 50 + "\n\n"
        
        for result in self.results:
            status = "✓ PASS" if result.passed else "✗ FAIL"
            report += f"{status}: {result.name}\n"
            report += f"  {result.message}\n"
            if result.details:
                for key, value in result.details.items():
                    report += f"    {key}: {value}\n"
            report += "\n"
        
        # Summary
        passed_count = sum(1 for r in self.results if r.passed)
        total_count = len(self.results)
        report += f"Summary: {passed_count}/{total_count} checks passed\n"
        
        return report


def run_system_checks() -> Dict:
    """
    Run all system checks.
    
    Returns:
        Dictionary with check results
    """
    checker = SystemChecker()
    all_passed = checker.run_all_checks()
    
    return {
        'all_passed': all_passed,
        'results': [r.to_dict() for r in checker.get_results()],
        'report': checker.get_report(),
    }
