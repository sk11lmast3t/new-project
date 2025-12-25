.PHONY: all install build dev clean release

# VENTEX AI Makefile
# Cross-platform build commands

all: install build

install:
	pnpm install

build:
	pnpm build

dev:
	pnpm dev

dev-desktop:
	pnpm dev:desktop

dev-landing:
	pnpm dev:landing

dev-admin:
	pnpm dev:admin

# Rust core build
build-core:
	cd packages/core && cargo build --release

# Desktop app release builds
release-windows:
	cd apps/desktop && pnpm tauri build --target x86_64-pc-windows-msvc

release-macos:
	cd apps/desktop && pnpm tauri build --target universal-apple-darwin

release-linux:
	cd apps/desktop && pnpm tauri build --target x86_64-unknown-linux-gnu

# Clean all build artifacts
clean:
	pnpm clean
	cd packages/core && cargo clean
	rm -rf node_modules
	rm -rf apps/*/node_modules
	rm -rf packages/*/node_modules

# Format all code
format:
	pnpm format
	cd packages/core && cargo fmt

# Run all lints
lint:
	pnpm lint
	cd packages/core && cargo clippy

# Run tests
test:
	pnpm test
	cd packages/core && cargo test

# Generate release notes
changelog:
	git cliff -o CHANGELOG.md

# Download AI models (first-time setup)
download-models:
	cd packages/core && cargo run --bin download-models

# Encrypt models for distribution
encrypt-models:
	cd packages/core && cargo run --bin encrypt-models
