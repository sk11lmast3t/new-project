<div align="center">

# VENTEX AI

### Infinite 3D scenes. Zero cloud. Your GPU only.

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Tauri](https://img.shields.io/badge/Tauri-v2-24C8DB?logo=tauri)](https://tauri.app)
[![Vue](https://img.shields.io/badge/Vue-3-4FC08D?logo=vue.js)](https://vuejs.org)
[![Rust](https://img.shields.io/badge/Rust-1.81-000000?logo=rust)](https://rust-lang.org)

**The first 100% offline, GPU-accelerated Text + Image → 3D Scene Composer**

[Download](https://ventex.ai/download) · [Documentation](https://docs.ventex.ai) · [Discord](https://discord.gg/ventex)

</div>

---

## ✨ Features

- **🎨 Text to 3D** — Describe anything, get instant 3D objects
- **🖼️ Image to 3D** — Upload reference images for perfect style transfer
- **🔒 100% Offline** — Your GPU, your data, no cloud needed
- **⚡ Real-time WebGPU** — Buttery smooth 60fps viewport
- **📦 One-click Export** — Direct to Blender, Unity, Unreal
- **🎯 Studio Quality** — 4K textures, PBR materials, mesh optimization

## 🚀 Quick Start

### Prerequisites

- Node.js 20+
- pnpm 9+
- Rust 1.81+
- CUDA 12+ (for GPU inference) or Metal (macOS)

### Installation

```bash
# Clone the repository
git clone https://github.com/ventex-ai/ventex-ai.git
cd ventex-ai

# Install dependencies
pnpm install

# Download AI models (first time only, ~2GB)
make download-models

# Start the desktop app
pnpm dev:desktop
```

## 📁 Project Structure

```
ventex-ai/
├── apps/
│   ├── desktop/      # Tauri v2 + Vue 3 desktop app
│   ├── landing/      # Next.js 14 marketing site
│   └── admin/        # Next.js 14 admin panel
├── packages/
│   ├── core/         # Rust ONNX inference engine
│   ├── shared/       # Shared TypeScript utilities
│   ├── ui/           # Vue 3 component library
│   └── updater/      # Delta update system
├── supabase/         # Database migrations
├── emails/           # Email templates
└── .github/workflows # CI/CD pipelines
```

## 🔧 Development

```bash
# Run all apps in development
pnpm dev

# Run specific apps
pnpm dev:desktop    # Desktop app
pnpm dev:landing    # Landing page
pnpm dev:admin      # Admin panel

# Build everything
pnpm build

# Run tests
pnpm test

# Format code
pnpm format
```

## 🏗️ Architecture

| Component | Technology | Purpose |
|-----------|------------|---------|
| Desktop Shell | Tauri v2 | Native windowing, FS access |
| Frontend | Vue 3 + Pinia | Reactive UI |
| 3D Viewport | TresJS + WebGPU | Real-time rendering |
| AI Inference | Rust + ONNX | GPU-accelerated generation |
| Styling | Shadcn/vue | Premium components |

## 💰 Pricing

| Plan | Price | Features |
|------|-------|----------|
| **Trial** | Free 14 days | Full access |
| **Indie** | $12/mo or $99/yr | Personal use |
| **Pro** | $29/mo or $249/yr | Commercial, 4K textures |
| **Studio** | $499/yr | 5 seats, priority support |

## 📜 License

MIT © VENTEX AI Team

---

<div align="center">

**Built with ❤️ for creators who demand offline power**

</div>
