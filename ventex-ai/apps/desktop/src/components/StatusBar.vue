<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useAppStore } from '../stores/app'
import { invoke } from '@tauri-apps/api/core'
import { Cpu, HardDrive, Zap } from 'lucide-vue-next'

const appStore = useAppStore()
const gpuUtilization = ref<number | null>(null)

let gpuPollInterval: number | null = null

async function updateGpuInfo() {
  try {
    const gpuInfo = await invoke<{
      available: boolean
      allocated_gb: number
      utilization_percent: number
    }>('get_gpu_info')
    
    if (gpuInfo.available) {
      gpuUtilization.value = Math.round(gpuInfo.utilization_percent)
    }
  } catch (error) {
    // Silently fail - GPU info is optional
  }
}

onMounted(() => {
  updateGpuInfo()
  // Poll GPU info every 5 seconds
  gpuPollInterval = window.setInterval(updateGpuInfo, 5000)
})

onUnmounted(() => {
  if (gpuPollInterval !== null) {
    clearInterval(gpuPollInterval)
  }
})
</script>

<template>
  <footer class="status-bar">
    <div class="status-left">
      <!-- License Status -->
      <div class="status-item" :class="{ active: appStore.isLicensed }">
        <div class="status-dot" :class="appStore.isLicensed ? 'success' : 'warning'"></div>
        <span>{{ appStore.licensePlan }}</span>
        <span v-if="appStore.licenseStatus?.days_remaining" class="days-left">
          · {{ appStore.licenseStatus.days_remaining }}d left
        </span>
      </div>
      
      <!-- Generation Status -->
      <div v-if="appStore.generationProgress" class="status-item generating">
        <div class="spinner"></div>
        <span>{{ appStore.generationProgress.message }}</span>
        <div v-if="appStore.generationProgress.progress > 0" class="progress-bar">
          <div 
            class="progress-fill" 
            :style="{ width: `${appStore.generationProgress.progress * 100}%` }"
          ></div>
        </div>
      </div>
    </div>

    <div class="status-right">
      <!-- System Info -->
      <div v-if="appStore.systemInfo" class="status-item">
        <Cpu :size="14" />
        <span>{{ appStore.systemInfo.gpu_name }}</span>
      </div>
      <div v-if="appStore.systemInfo" class="status-item">
        <HardDrive :size="14" />
        <span>{{ Math.round(appStore.systemInfo.gpu_memory_mb / 1024) }}GB VRAM</span>
        <span v-if="gpuUtilization !== null" class="gpu-util">
          ({{ gpuUtilization }}% used)
        </span>
      </div>
      <div class="status-item">
        <Zap :size="14" />
        <span>v{{ appStore.systemInfo?.app_version || '0.1.0' }}</span>
      </div>
    </div>
  </footer>
</template>

<style scoped>
.status-bar {
  height: 28px;
  background: var(--color-bg-tertiary);
  border-top: 1px solid var(--color-border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 0.75rem;
  font-size: 0.75rem;
}

.status-left,
.status-right {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  color: var(--color-text-muted);
}

.status-item.active {
  color: var(--color-text-secondary);
}

.status-item.generating {
  color: var(--color-accent);
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

.status-dot.success {
  background: var(--color-success);
}

.status-dot.warning {
  background: var(--color-warning);
}

.days-left {
  color: var(--color-text-muted);
}

.spinner {
  width: 12px;
  height: 12px;
  border: 2px solid transparent;
  border-top-color: var(--color-accent);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.progress-bar {
  width: 80px;
  height: 4px;
  background: var(--color-bg-hover);
  border-radius: 2px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: var(--color-accent);
  transition: width 0.3s ease;
}

.gpu-util {
  color: var(--color-text-muted);
  font-size: 0.7rem;
}
</style>
