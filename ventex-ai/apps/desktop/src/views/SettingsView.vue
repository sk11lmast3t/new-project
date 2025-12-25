<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useAppStore } from '../stores/app'
import { ArrowLeft, Monitor, Palette, Shield, Download } from 'lucide-vue-next'

const appStore = useAppStore()
const router = useRouter()
</script>

<template>
  <div class="settings-view">
    <div class="settings-container">
      <!-- Header -->
      <div class="settings-header">
        <button class="back-btn" @click="router.push('/')">
          <ArrowLeft :size="20" />
        </button>
        <h1>Settings</h1>
      </div>

      <!-- Settings sections -->
      <div class="settings-sections">
        <!-- General -->
        <section class="settings-section">
          <div class="section-header">
            <Monitor :size="18" />
            <h2>General</h2>
          </div>
          <div class="settings-list">
            <div class="setting-item">
              <div class="setting-info">
                <span class="setting-label">Auto-save interval</span>
                <span class="setting-desc">Automatically save project every 30 seconds</span>
              </div>
              <select class="setting-select">
                <option value="15">15 seconds</option>
                <option value="30" selected>30 seconds</option>
                <option value="60">1 minute</option>
                <option value="300">5 minutes</option>
              </select>
            </div>
            <div class="setting-item">
              <div class="setting-info">
                <span class="setting-label">Default export format</span>
                <span class="setting-desc">Format used when exporting to Blender</span>
              </div>
              <select class="setting-select">
                <option value="glb" selected>GLB</option>
                <option value="gltf">GLTF</option>
                <option value="obj">OBJ</option>
                <option value="fbx">FBX</option>
              </select>
            </div>
          </div>
        </section>

        <!-- Appearance -->
        <section class="settings-section">
          <div class="section-header">
            <Palette :size="18" />
            <h2>Appearance</h2>
          </div>
          <div class="settings-list">
            <div class="setting-item">
              <div class="setting-info">
                <span class="setting-label">Theme</span>
                <span class="setting-desc">Application color scheme</span>
              </div>
              <select class="setting-select">
                <option value="dark" selected>Dark</option>
                <option value="light">Light</option>
                <option value="system">System</option>
              </select>
            </div>
            <div class="setting-item">
              <div class="setting-info">
                <span class="setting-label">Viewport quality</span>
                <span class="setting-desc">Higher quality uses more GPU resources</span>
              </div>
              <select class="setting-select">
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high" selected>High</option>
                <option value="ultra">Ultra</option>
              </select>
            </div>
          </div>
        </section>

        <!-- License -->
        <section class="settings-section">
          <div class="section-header">
            <Shield :size="18" />
            <h2>License</h2>
          </div>
          <div class="license-info">
            <div class="license-status">
              <span class="status-badge" :class="appStore.isLicensed ? 'active' : 'inactive'">
                {{ appStore.isLicensed ? 'Active' : 'Inactive' }}
              </span>
              <span class="plan-name">{{ appStore.licensePlan }}</span>
            </div>
            <div v-if="appStore.licenseStatus?.days_remaining" class="license-expiry">
              {{ appStore.licenseStatus.days_remaining }} days remaining
            </div>
            <button class="btn-outline" @click="router.push('/activation')">
              Change License
            </button>
          </div>
        </section>

        <!-- Updates -->
        <section class="settings-section">
          <div class="section-header">
            <Download :size="18" />
            <h2>Updates</h2>
          </div>
          <div class="settings-list">
            <div class="setting-item">
              <div class="setting-info">
                <span class="setting-label">Auto-update</span>
                <span class="setting-desc">Automatically install updates when available</span>
              </div>
              <label class="toggle">
                <input type="checkbox" checked />
                <span class="toggle-slider"></span>
              </label>
            </div>
            <div class="setting-item">
              <div class="setting-info">
                <span class="setting-label">Current version</span>
                <span class="setting-desc">{{ appStore.systemInfo?.app_version || '0.1.0' }}</span>
              </div>
              <button class="btn-secondary">Check for Updates</button>
            </div>
          </div>
        </section>

        <!-- About -->
        <section class="settings-section about">
          <div class="about-content">
            <p class="version">VENTEX AI v{{ appStore.systemInfo?.app_version || '0.1.0' }}</p>
            <p class="copyright">© 2024 VENTEX AI Team. All rights reserved.</p>
            <div class="about-links">
              <a href="https://ventex.ai" target="_blank">Website</a>
              <a href="https://docs.ventex.ai" target="_blank">Documentation</a>
              <a href="https://discord.gg/ventex" target="_blank">Discord</a>
            </div>
          </div>
        </section>
      </div>
    </div>
  </div>
</template>

<style scoped>
.settings-view {
  flex: 1;
  overflow-y: auto;
  padding: 2rem;
}

.settings-container {
  max-width: 640px;
  margin: 0 auto;
}

.settings-header {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 2rem;
}

.back-btn {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: 10px;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all 0.2s;
}

.back-btn:hover {
  background: var(--color-bg-hover);
  color: var(--color-text-primary);
}

.settings-header h1 {
  font-size: 1.5rem;
  font-weight: 600;
}

.settings-sections {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.settings-section {
  background: var(--color-bg-secondary);
  border: 1px solid var(--color-border);
  border-radius: 16px;
  padding: 1.5rem;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1.25rem;
  color: var(--color-accent);
}

.section-header h2 {
  font-size: 1rem;
  font-weight: 600;
  color: var(--color-text-primary);
}

.settings-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.setting-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
}

.setting-info {
  flex: 1;
}

.setting-label {
  display: block;
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--color-text-primary);
  margin-bottom: 0.25rem;
}

.setting-desc {
  font-size: 0.75rem;
  color: var(--color-text-muted);
}

.setting-select {
  padding: 0.5rem 1rem;
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  color: var(--color-text-primary);
  font-size: 0.875rem;
  cursor: pointer;
}

.toggle {
  position: relative;
  width: 44px;
  height: 24px;
}

.toggle input {
  opacity: 0;
  width: 0;
  height: 0;
}

.toggle-slider {
  position: absolute;
  inset: 0;
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.toggle-slider::before {
  content: '';
  position: absolute;
  width: 18px;
  height: 18px;
  left: 2px;
  top: 2px;
  background: var(--color-text-muted);
  border-radius: 50%;
  transition: all 0.2s;
}

.toggle input:checked + .toggle-slider {
  background: var(--color-accent);
  border-color: var(--color-accent);
}

.toggle input:checked + .toggle-slider::before {
  transform: translateX(20px);
  background: white;
}

.license-info {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.license-status {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.status-badge {
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
}

.status-badge.active {
  background: rgba(34, 197, 94, 0.2);
  color: var(--color-success);
}

.status-badge.inactive {
  background: rgba(245, 158, 11, 0.2);
  color: var(--color-warning);
}

.plan-name {
  font-weight: 600;
  color: var(--color-text-primary);
}

.license-expiry {
  font-size: 0.875rem;
  color: var(--color-text-secondary);
}

.btn-outline {
  align-self: flex-start;
  padding: 0.5rem 1rem;
  background: transparent;
  border: 1px solid var(--color-border);
  border-radius: 8px;
  color: var(--color-text-secondary);
  font-size: 0.875rem;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-outline:hover {
  border-color: var(--color-accent);
  color: var(--color-accent);
}

.btn-secondary {
  padding: 0.5rem 1rem;
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  color: var(--color-text-primary);
  font-size: 0.75rem;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-secondary:hover {
  background: var(--color-bg-hover);
}

.settings-section.about {
  background: transparent;
  border: none;
  padding: 1rem 0;
}

.about-content {
  text-align: center;
}

.version {
  font-weight: 600;
  color: var(--color-text-secondary);
  margin-bottom: 0.25rem;
}

.copyright {
  font-size: 0.75rem;
  color: var(--color-text-muted);
  margin-bottom: 1rem;
}

.about-links {
  display: flex;
  justify-content: center;
  gap: 1.5rem;
}

.about-links a {
  font-size: 0.875rem;
  color: var(--color-accent);
  text-decoration: none;
}

.about-links a:hover {
  text-decoration: underline;
}
</style>
