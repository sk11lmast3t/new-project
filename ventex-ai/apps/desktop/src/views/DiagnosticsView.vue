<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { invoke } from '@tauri-apps/api/core'
import { useAppStore } from '../stores/app'
import { Download, RefreshCw, Copy, CheckCircle, XCircle, AlertCircle } from 'lucide-vue-next'

const appStore = useAppStore()

const systemInfo = ref<any>(null)
const systemCheck = ref<any>(null)
const gpuInfo = ref<any>(null)
const licenseStatus = ref<any>(null)
const backendHealth = ref<boolean | null>(null)
const logs = ref<string[]>([])
const isLoading = ref(false)

async function loadDiagnostics() {
  isLoading.value = true
  try {
    systemInfo.value = await invoke('get_system_info')
    systemCheck.value = await invoke('get_system_check')
    gpuInfo.value = await invoke('get_gpu_info')
    licenseStatus.value = await invoke('get_license_status')
    
    // Check backend health
    try {
      const response = await fetch('http://127.0.0.1:8000/health')
      backendHealth.value = response.ok
    } catch {
      backendHealth.value = false
    }
    
    // Load recent logs (would need log reading command)
    logs.value = ['Log loading not yet implemented']
  } catch (error) {
    console.error('Failed to load diagnostics:', error)
  } finally {
    isLoading.value = false
  }
}

function copyDiagnostics() {
  const diagnostics = {
    systemInfo: systemInfo.value,
    systemCheck: systemCheck.value,
    gpuInfo: gpuInfo.value,
    licenseStatus: licenseStatus.value,
    backendHealth: backendHealth.value,
  }
  
  const text = JSON.stringify(diagnostics, null, 2)
  navigator.clipboard.writeText(text)
}

function exportDiagnostics() {
  const diagnostics = {
    systemInfo: systemInfo.value,
    systemCheck: systemCheck.value,
    gpuInfo: gpuInfo.value,
    licenseStatus: licenseStatus.value,
    backendHealth: backendHealth.value,
    timestamp: new Date().toISOString(),
  }
  
  const blob = new Blob([JSON.stringify(diagnostics, null, 2)], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `ventex-diagnostics-${Date.now()}.json`
  a.click()
  URL.revokeObjectURL(url)
}

onMounted(() => {
  loadDiagnostics()
})
</script>

<template>
  <div class="diagnostics-view">
    <div class="diagnostics-header">
      <h1>Diagnostics</h1>
      <div class="header-actions">
        <button class="btn-secondary" @click="loadDiagnostics" :disabled="isLoading">
          <RefreshCw :size="16" :class="{ spinner: isLoading }" />
          Refresh
        </button>
        <button class="btn-secondary" @click="copyDiagnostics">
          <Copy :size="16" />
          Copy
        </button>
        <button class="btn-primary" @click="exportDiagnostics">
          <Download :size="16" />
          Export
        </button>
      </div>
    </div>

    <div v-if="isLoading" class="loading-state">
      <RefreshCw class="spinner" :size="24" />
      <p>Loading diagnostics...</p>
    </div>

    <div v-else class="diagnostics-content">
      <!-- System Information -->
      <div class="diagnostics-section">
        <h2>System Information</h2>
        <div v-if="systemInfo" class="info-grid">
          <div class="info-item">
            <span class="info-label">OS:</span>
            <span class="info-value">{{ systemInfo.os }} {{ systemInfo.arch }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">App Version:</span>
            <span class="info-value">{{ systemInfo.app_version }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">Core Version:</span>
            <span class="info-value">{{ systemInfo.core_version }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">System Memory:</span>
            <span class="info-value">{{ Math.round(systemInfo.system_memory_mb / 1024) }}GB</span>
          </div>
        </div>
      </div>

      <!-- GPU Information -->
      <div class="diagnostics-section">
        <h2>GPU Information</h2>
        <div v-if="systemCheck" class="status-grid">
          <div class="status-item" :class="{ pass: systemCheck.gpu_available, fail: !systemCheck.gpu_available }">
            <CheckCircle v-if="systemCheck.gpu_available" :size="20" />
            <XCircle v-else :size="20" />
            <div>
              <div class="status-label">GPU Available</div>
              <div class="status-value">{{ systemCheck.gpu_name || 'Not detected' }}</div>
            </div>
          </div>
          <div class="status-item" :class="{ pass: systemCheck.min_vram_met, warn: !systemCheck.min_vram_met }">
            <CheckCircle v-if="systemCheck.min_vram_met" :size="20" />
            <AlertCircle v-else :size="20" />
            <div>
              <div class="status-label">VRAM</div>
              <div class="status-value">
                {{ systemCheck.vram_mb ? `${Math.round(systemCheck.vram_mb / 1024)}GB` : 'Unknown' }}
              </div>
            </div>
          </div>
        </div>
        <div v-if="gpuInfo && gpuInfo.available" class="info-grid">
          <div class="info-item">
            <span class="info-label">Allocated:</span>
            <span class="info-value">{{ gpuInfo.allocated_gb.toFixed(2) }}GB</span>
          </div>
          <div class="info-item">
            <span class="info-label">Reserved:</span>
            <span class="info-value">{{ gpuInfo.reserved_gb.toFixed(2) }}GB</span>
          </div>
          <div class="info-item">
            <span class="info-label">Max Allocated:</span>
            <span class="info-value">{{ gpuInfo.max_allocated_gb.toFixed(2) }}GB</span>
          </div>
        </div>
      </div>

      <!-- Backend Health -->
      <div class="diagnostics-section">
        <h2>Backend Status</h2>
        <div class="status-item" :class="{ pass: backendHealth === true, fail: backendHealth === false }">
          <CheckCircle v-if="backendHealth === true" :size="20" />
          <XCircle v-else-if="backendHealth === false" :size="20" />
          <AlertCircle v-else :size="20" />
          <div>
            <div class="status-label">Backend API</div>
            <div class="status-value">
              {{ backendHealth === true ? 'Running' : backendHealth === false ? 'Not responding' : 'Checking...' }}
            </div>
          </div>
        </div>
      </div>

      <!-- License Status -->
      <div class="diagnostics-section">
        <h2>License Status</h2>
        <div v-if="licenseStatus" class="info-grid">
          <div class="info-item">
            <span class="info-label">Valid:</span>
            <span class="info-value" :class="{ success: licenseStatus.is_valid, error: !licenseStatus.is_valid }">
              {{ licenseStatus.is_valid ? 'Yes' : 'No' }}
            </span>
          </div>
          <div class="info-item">
            <span class="info-label">Plan:</span>
            <span class="info-value">{{ licenseStatus.plan }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">Days Remaining:</span>
            <span class="info-value">{{ licenseStatus.days_remaining }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">Email:</span>
            <span class="info-value">{{ licenseStatus.email || 'N/A' }}</span>
          </div>
        </div>
      </div>

      <!-- Logs -->
      <div class="diagnostics-section">
        <h2>Recent Logs</h2>
        <div class="logs-container">
          <pre class="logs-content">{{ logs.join('\n') || 'No logs available' }}</pre>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.diagnostics-view {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  padding: 2rem;
  overflow-y: auto;
}

.diagnostics-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.diagnostics-header h1 {
  margin: 0;
  color: var(--color-text-primary);
}

.header-actions {
  display: flex;
  gap: 0.75rem;
}

.btn-primary,
.btn-secondary {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  border-radius: 6px;
  font-size: 0.875rem;
  font-weight: 500;
  cursor: pointer;
  border: none;
  transition: all 0.2s;
}

.btn-primary {
  background: var(--color-accent);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  opacity: 0.9;
}

.btn-secondary {
  background: var(--color-bg-tertiary);
  color: var(--color-text-primary);
  border: 1px solid var(--color-border);
}

.btn-secondary:hover:not(:disabled) {
  background: var(--color-bg-hover);
}

.btn-secondary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 4rem;
  color: var(--color-text-secondary);
}

.spinner {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.diagnostics-content {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.diagnostics-section {
  background: var(--color-bg-secondary);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  padding: 1.5rem;
}

.diagnostics-section h2 {
  margin: 0 0 1rem 0;
  font-size: 1.125rem;
  color: var(--color-text-primary);
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.info-label {
  font-size: 0.875rem;
  color: var(--color-text-muted);
}

.info-value {
  font-size: 1rem;
  color: var(--color-text-primary);
  font-weight: 500;
}

.info-value.success {
  color: var(--color-success);
}

.info-value.error {
  color: var(--color-error);
}

.status-grid {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: var(--color-bg-tertiary);
  border-radius: 6px;
  border: 1px solid var(--color-border);
}

.status-item.pass {
  border-color: var(--color-success);
}

.status-item.fail {
  border-color: var(--color-error);
}

.status-item.warn {
  border-color: var(--color-warning);
}

.status-label {
  font-weight: 500;
  color: var(--color-text-primary);
  margin-bottom: 0.25rem;
}

.status-value {
  font-size: 0.875rem;
  color: var(--color-text-secondary);
}

.logs-container {
  background: var(--color-bg-primary);
  border: 1px solid var(--color-border);
  border-radius: 6px;
  padding: 1rem;
  max-height: 400px;
  overflow-y: auto;
}

.logs-content {
  margin: 0;
  font-family: 'Courier New', monospace;
  font-size: 0.75rem;
  color: var(--color-text-secondary);
  white-space: pre-wrap;
  word-break: break-all;
}
</style>

