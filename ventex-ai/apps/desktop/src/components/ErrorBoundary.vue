<script setup lang="ts">
import { ref, onErrorCaptured } from 'vue'
import { AlertCircle, X, Copy, ExternalLink } from 'lucide-vue-next'

interface ErrorInfo {
  message: string
  stack?: string
  componentStack?: string
}

const error = ref<ErrorInfo | null>(null)
const showDetails = ref(false)

onErrorCaptured((err: Error, instance, info) => {
  error.value = {
    message: err.message || 'An unexpected error occurred',
    stack: err.stack,
    componentStack: info,
  }
  return false // Prevent error from propagating
})

function copyError() {
  if (!error.value) return
  
  const errorText = [
    error.value.message,
    error.value.stack,
    error.value.componentStack,
  ].filter(Boolean).join('\n\n')
  
  navigator.clipboard.writeText(errorText)
}

function reportIssue() {
  const githubUrl = 'https://github.com/ventex-ai/ventex/issues/new'
  const errorText = error.value 
    ? `Error: ${error.value.message}\n\nStack:\n${error.value.stack || 'N/A'}`
    : 'Unknown error'
  
  const body = encodeURIComponent(errorText)
  window.open(`${githubUrl}?body=${body}`, '_blank')
}

function dismiss() {
  error.value = null
  showDetails.value = false
}
</script>

<template>
  <div v-if="error" class="error-boundary">
    <div class="error-dialog">
      <div class="error-header">
        <div class="error-icon">
          <AlertCircle :size="24" />
        </div>
        <h3>Something went wrong</h3>
        <button class="close-btn" @click="dismiss">
          <X :size="20" />
        </button>
      </div>
      
      <div class="error-content">
        <p class="error-message">{{ error.message }}</p>
        
        <div v-if="showDetails" class="error-details">
          <pre v-if="error.stack">{{ error.stack }}</pre>
          <pre v-if="error.componentStack">Component: {{ error.componentStack }}</pre>
        </div>
        
        <button 
          class="toggle-details"
          @click="showDetails = !showDetails"
        >
          {{ showDetails ? 'Hide' : 'Show' }} Technical Details
        </button>
      </div>
      
      <div class="error-actions">
        <button class="action-btn secondary" @click="copyError">
          <Copy :size="16" />
          Copy Error
        </button>
        <button class="action-btn secondary" @click="reportIssue">
          <ExternalLink :size="16" />
          Report Issue
        </button>
        <button class="action-btn primary" @click="dismiss">
          Dismiss
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.error-boundary {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10000;
  padding: 1rem;
}

.error-dialog {
  background: var(--color-bg-secondary);
  border: 1px solid var(--color-border);
  border-radius: 12px;
  max-width: 600px;
  width: 100%;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
}

.error-header {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1.5rem;
  border-bottom: 1px solid var(--color-border);
}

.error-icon {
  color: var(--color-error);
  flex-shrink: 0;
}

.error-header h3 {
  flex: 1;
  margin: 0;
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--color-text-primary);
}

.close-btn {
  background: none;
  border: none;
  color: var(--color-text-secondary);
  cursor: pointer;
  padding: 0.25rem;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 4px;
  transition: background 0.2s;
}

.close-btn:hover {
  background: var(--color-bg-hover);
}

.error-content {
  padding: 1.5rem;
}

.error-message {
  color: var(--color-text-primary);
  margin: 0 0 1rem 0;
  line-height: 1.6;
}

.error-details {
  margin: 1rem 0;
  padding: 1rem;
  background: var(--color-bg-tertiary);
  border-radius: 8px;
  max-height: 300px;
  overflow-y: auto;
}

.error-details pre {
  margin: 0;
  font-family: 'Courier New', monospace;
  font-size: 0.75rem;
  color: var(--color-text-secondary);
  white-space: pre-wrap;
  word-break: break-all;
}

.toggle-details {
  background: none;
  border: none;
  color: var(--color-accent);
  cursor: pointer;
  font-size: 0.875rem;
  padding: 0.5rem 0;
  text-decoration: underline;
}

.toggle-details:hover {
  opacity: 0.8;
}

.error-actions {
  display: flex;
  gap: 0.75rem;
  padding: 1.5rem;
  border-top: 1px solid var(--color-border);
  justify-content: flex-end;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  border-radius: 6px;
  font-size: 0.875rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  border: 1px solid transparent;
}

.action-btn.primary {
  background: var(--color-accent);
  color: white;
  border-color: var(--color-accent);
}

.action-btn.primary:hover {
  opacity: 0.9;
}

.action-btn.secondary {
  background: var(--color-bg-tertiary);
  color: var(--color-text-primary);
  border-color: var(--color-border);
}

.action-btn.secondary:hover {
  background: var(--color-bg-hover);
}
</style>




