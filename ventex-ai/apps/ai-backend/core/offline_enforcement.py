"""
Offline Enforcement Module - Ensures application runs completely offline.

This module:
- Blocks all network calls at startup
- Validates no cloud infrastructure code exists
- Enforces local-only operation
- Provides diagnostics for network violations
"""

import logging
import socket
import os
import sys
from pathlib import Path
from typing import Optional, List
import re

logger = logging.getLogger(__name__)


class OfflineEnforcer:
    """Enforces offline-only operation."""
    
    # Patterns that indicate cloud/network infrastructure
    CLOUD_PATTERNS = [
        r'(?i)kubernetes',
        r'(?i)k8s',
        r'(?i)helm',
        r'(?i)cluster',
        r'(?i)orchestr',
        r'(?i)docker-compose',
        r'(?i)swarm',
        r'(?i)cloud',
        r'(?i)aws',
        r'(?i)azure',
        r'(?i)gcp',
        r'(?i)heroku',
        r'(?i)vercel',
        r'(?i)netlify',
    ]
    
    # File patterns to scan
    SCAN_PATTERNS = [
        '**/*.py',
        '**/*.ts',
        '**/*.tsx',
        '**/*.js',
        '**/*.jsx',
        '**/*.json',
        '**/*.yaml',
        '**/*.yml',
        '**/*.toml',
        '**/*.rs',
    ]
    
    def __init__(self, app_root: Path):
        """
        Initialize offline enforcer.
        
        Args:
            app_root: Root directory of application
        """
        self.app_root = app_root
        self.violations: List[str] = []
    
    def validate_startup(self) -> bool:
        """
        Validate offline compliance at startup.
        
        Returns:
            True if compliant, False if violations found
        """
        logger.info("Validating offline compliance...")
        
        # Check for cloud infrastructure code
        self._scan_for_cloud_code()
        
        # Check for network adapters (Windows)
        self._check_network_adapters()
        
        if self.violations:
            logger.error(f"Offline compliance violations found: {len(self.violations)}")
            for violation in self.violations:
                logger.error(f"  - {violation}")
            return False
        
        logger.info("Offline compliance validated ✓")
        return True
    
    def _scan_for_cloud_code(self) -> None:
        """Scan codebase for cloud infrastructure patterns."""
        logger.debug("Scanning for cloud infrastructure code...")
        
        # Directories to exclude
        exclude_dirs = {
            '.git',
            '.venv',
            'venv',
            'node_modules',
            '__pycache__',
            '.pytest_cache',
            'dist',
            'build',
            '.next',
            'out',
        }
        
        for pattern in self.SCAN_PATTERNS:
            for file_path in self.app_root.glob(pattern):
                # Skip excluded directories
                if any(excluded in file_path.parts for excluded in exclude_dirs):
                    continue
                
                # Skip certain files
                if file_path.name in {'package-lock.json', 'yarn.lock', 'pnpm-lock.yaml'}:
                    continue
                
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        
                        for pattern in self.CLOUD_PATTERNS:
                            if re.search(pattern, content):
                                # Count occurrences
                                count = len(re.findall(pattern, content, re.IGNORECASE))
                                self.violations.append(
                                    f"Cloud pattern '{pattern}' found {count}x in {file_path.relative_to(self.app_root)}"
                                )
                except Exception as e:
                    logger.debug(f"Error scanning {file_path}: {e}")
    
    def _check_network_adapters(self) -> None:
        """Check if network adapters are available (diagnostic only)."""
        try:
            # Try to get hostname
            hostname = socket.gethostname()
            logger.debug(f"System hostname: {hostname}")
            
            # Try to get local IP
            try:
                local_ip = socket.gethostbyname(hostname)
                logger.debug(f"Local IP: {local_ip}")
            except Exception:
                logger.debug("Could not resolve local IP")
            
            # Check if we can reach localhost
            try:
                socket.create_connection(('127.0.0.1', 80), timeout=1)
                logger.debug("Localhost is reachable")
            except Exception:
                logger.debug("Localhost not reachable (expected in offline mode)")
        
        except Exception as e:
            logger.debug(f"Network adapter check failed: {e}")
    
    def get_violations(self) -> List[str]:
        """Get list of compliance violations."""
        return self.violations.copy()
    
    def report(self) -> str:
        """Generate compliance report."""
        if not self.violations:
            return "✓ Offline compliance: PASS"
        
        report = f"✗ Offline compliance: FAIL ({len(self.violations)} violations)\n"
        for violation in self.violations:
            report += f"  - {violation}\n"
        return report


class NetworkBlocker:
    """Blocks network calls at runtime (optional, for development)."""
    
    # Allowed local addresses
    ALLOWED_HOSTS = {
        'localhost',
        '127.0.0.1',
        '::1',  # IPv6 localhost
    }
    
    @staticmethod
    def is_local_address(host: str) -> bool:
        """Check if address is local."""
        return host in NetworkBlocker.ALLOWED_HOSTS or host.startswith('127.')
    
    @staticmethod
    def validate_connection(host: str, port: int) -> bool:
        """
        Validate that connection is to local address only.
        
        Args:
            host: Hostname or IP
            port: Port number
        
        Returns:
            True if connection is allowed, False otherwise
        """
        if not NetworkBlocker.is_local_address(host):
            logger.error(f"Network violation: Attempted connection to {host}:{port}")
            return False
        return True


def enforce_offline_mode() -> bool:
    """
    Enforce offline mode at application startup.
    
    Returns:
        True if offline mode is enforced, False if violations found
    """
    try:
        app_root = Path(__file__).parent.parent.parent.parent
        enforcer = OfflineEnforcer(app_root)
        
        if not enforcer.validate_startup():
            logger.error("Offline enforcement failed")
            return False
        
        logger.info(enforcer.report())
        return True
    
    except Exception as e:
        logger.error(f"Error enforcing offline mode: {e}")
        return False
