# Offline Text-to-3D Generator

## Overview
This is a professional, offline-capable AI system for generating 3D models from text descriptions.
It features a secure, layered architecture with offline licensing and DRM.

## Installation
1. Run `installer.iss` using Inno Setup Compiler to build the Windows Installer.
2. OR run `install.bat` to setup the environment manually.

## Usage
Run `run_app.bat` to start the application.

## Directory Structure
- `/core`: Main application logic.
  - `/core/main.py`: Entry point.
  - `/core/server.py`: UI Logic.
  - `/core/inference`: NIM service management.
  - `/core/licensing`: DRM and Hardware ID logic.
  - `/core/config`: Configuration.

## Licensing
This software requires a valid `license.json` file.
See `OFFLINE_LICENSING.md` for details.

## Requirements
- Windows 10/11
- NVIDIA GPU (16GB+ VRAM recommended)
- Python 3.10+
- Conda (optional but recommended)
