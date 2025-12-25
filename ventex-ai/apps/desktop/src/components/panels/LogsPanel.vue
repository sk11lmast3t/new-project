<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { useAppStore } from '../../stores/app'
import { ChevronDown, X } from 'lucide-vue-next'

const appStore = useAppStore()

interface LogEntry {
  id: string
  timestamp: number
  level: 'info' | 'warning' | 'error' | 'success'
  message: string
}

const logs = ref<LogEntry[]>([])
const isExpanded = ref(false)
const autoScroll = ref(true)
const logsContainer = ref<HTMLElement | null>(null)

/**
 * Add log entry
 */
function addLog(message: string, level: 'info' | 'warning' | 'error' | 'success' = 'info') {
  const entry: LogEntry = {
    id: `log-${Date.now()}-${Math.random()}`,
    timestamp: Date.now(),
    level,
    message,
  }
  
  logs.value.push(entry)
  
  // Keep only last 100 logs
  if (logs.value.length > 100) {
    logs.value.shift()
  }
  
  // Auto-scroll to bottom
  if (autoScroll.value) {
    setTimeout(() => {
      if (logsContainer.value) {
        logsContainer.value.scrollTop = logsContainer.value.scrollHeight
      }
    }, 0)
  }
}

/**
 * Clear all logs
 */
function clearLogs() {
  logs.value = []
}

/**
 * Watch generation progress and add logs
 */
watch(
  () => appStore.generationProgress,
  (progress) => {
    if (progress) {
      if (progress.is_error) {
        addLog(`❌ ${progress.message}`, 'error')
      } else if (progress.is_complete) {
        addLog(`✓ ${progress.message}`, 'success')
      } else {
        addLog(`⏳ ${progress.stage}: ${progress.message}`, 'info')
      }
    }
  },
  { deep: true }
)

/**
 * Format timestamp
 */
function formatTime(timestamp: number): string {
  const date = new Date(timestamp)
  return date.toLocaleTimeString('en-US', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false,
  })
}

/**
 * Get log level color
 */
function getLevelColor(level: string): string {
  switch (level) {
    case 'error':
      return 'var(--color-error)'
    case 'warning':
      return 'var(--color-warning)'
    case 'success':
      return 'var(--color-success)'
    default:
      return 'var(--color-text-secondary)'
  }
}

// Initialize with startup message
addLog('VENTEX AI initialized', 'info')
</script>

<template>
  <div class="logs-panel">
    <!-- Header -->
    <div class="logs-header">
      <div class="header-left">
        <button
          class="expand-btn"
          :class="{ expanded: isExpanded }"
          @click="isExpanded = !isExpanded"
          title="Toggle logs"
        >
          <ChevronDown :size="16" />
        </button>
        <span class="header-title">Logs</span>
        <span class="log-count">{{ logs.length }}</span>
      </div>
      
      <div class="header-right">
        <label class="auto-scroll-toggle">
          <input v-model="autoScroll" type="checkbox" />
          <span>Auto-scroll</span>
        </label>
        <button
          class="clear-btn"
          @click="clearLogs"
          title="Clear logs"
        >
          <X :size="14" />
        </button>
      </div>
    </div>

    <!-- Logs Container -->
    <div
      v-if="isExpanded"
      ref="logsContainer"
      class="logs-container"
    >
      <div v-if="logs.length === 0" class="empty-logs">
        <p>No logs yet</p>
      </div>
      
      <div v-else class="logs-list">
        <div
          v-for="log in logs"
          :key="log.id"
          class="log-entry"
          :class="`level-${log.level}`"
        >
          <div class="log-time">{{ formatTime(log.timestamp) }}</div>
          <div class="log-level" :style="{ color: getLevelColor(log.level) }">
            {{ log.level.toUpperCase() }}
          </div>
          <div class="log-message">{{ log.message }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.logs-panel {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: var(--color-bg-secondary);
  color: var(--color-text-primary);
  border-top: 1px solid var(--color-border);
}

.logs-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.75rem 1rem;
  background: var(--color-bg-tertiary);
  border-bottom: 1px solid var(--color-border);
  flex-shrink: 0;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.expand-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  background: transparent;
  border: none;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: transform 0.2s;
}

.expand-btn.expanded {
  transform: rotate(180deg);
}

.expand-btn:hover {
  color: var(--color-text-primary);
}

.header-title {
  font-size: 0.875rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.log-count {
  font-size: 0.75rem;
  color: var(--color-text-muted);
  background: var(--color-bg-secondary);
  padding: 2px 6px;
  border-radius: 3px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.auto-scroll-toggle {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.75rem;
  color: var(--color-text-secondary);
  cursor: pointer;
}

.auto-scroll-toggle input {
  cursor: pointer;
}

.clear-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  background: transparent;
  border: none;
  color: var(--color-text-muted);
  cursor: pointer;
  border-radius: 4px;
  transition: all 0.2s;
}

.clear-btn:hover {
  background: var(--color-bg-hover);
  color: var(--color-text-primary);
}

.logs-container {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
}

.empty-logs {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-text-muted);
  font-size: 0.875rem;
}

.logs-list {
  display: flex;
  flex-direction: column;
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 0.75rem;
}

.log-entry {
  display: grid;
  grid-template-columns: 60px 60px 1fr;
  gap: 0.75rem;
  padding: 0.5rem 1rem;
  border-bottom: 1px solid var(--color-border);
  align-items: center;
  transition: background 0.2s;
}

.log-entry:hover {
  background: var(--color-bg-hover);
}

.log-entry.level-error {
  background: rgba(239, 68, 68, 0.05);
}

.log-entry.level-warning {
  background: rgba(245, 158, 11, 0.05);
}

.log-entry.level-success {
  background: rgba(34, 197, 94, 0.05);
}

.log-time {
  color: var(--color-text-muted);
  font-weight: 600;
  text-align: right;
}

.log-level {
  font-weight: 700;
  text-align: center;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.log-message {
  color: var(--color-text-secondary);
  word-break: break-word;
  white-space: pre-wrap;
}

/* Scrollbar styling */
.logs-container::-webkit-scrollbar {
  width: 6px;
}

.logs-container::-webkit-scrollbar-track {
  background: transparent;
}

.logs-container::-webkit-scrollbar-thumb {
  background: var(--color-border);
  border-radius: 3px;
}

.logs-container::-webkit-scrollbar-thumb:hover {
  background: var(--color-text-muted);
}
</style>
