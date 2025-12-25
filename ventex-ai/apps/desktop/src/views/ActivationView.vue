<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAppStore } from '../stores/app'
import { Key, Sparkles, ArrowRight } from 'lucide-vue-next'

const appStore = useAppStore()
const router = useRouter()

const licenseKey = ref('')
const error = ref('')
const isLoading = ref(false)

async function handleActivate() {
  if (!licenseKey.value.trim()) {
    error.value = 'Please enter a license key'
    return
  }

  isLoading.value = true
  error.value = ''

  try {
    await appStore.activateLicense(licenseKey.value)
    router.push('/')
  } catch (e) {
    error.value = 'Invalid license key. Please try again.'
  } finally {
    isLoading.value = false
  }
}

async function handleStartTrial() {
  isLoading.value = true
  error.value = ''

  try {
    await appStore.startTrial()
    router.push('/')
  } catch (e) {
    error.value = 'Could not start trial. Please try again.'
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div class="activation-view">
    <div class="activation-card glass">
      <!-- Logo -->
      <div class="logo-section">
        <div class="logo-icon animate-pulse-glow">
          <svg viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M24 4L44 14V34L24 44L4 34V14L24 4Z" stroke="url(#actGradient)" stroke-width="2" fill="none"/>
            <path d="M24 4L24 44" stroke="url(#actGradient)" stroke-width="2"/>
            <path d="M4 14L44 34" stroke="url(#actGradient)" stroke-width="1.5" opacity="0.5"/>
            <path d="M44 14L4 34" stroke="url(#actGradient)" stroke-width="1.5" opacity="0.5"/>
            <defs>
              <linearGradient id="actGradient" x1="4" y1="4" x2="44" y2="44">
                <stop offset="0%" stop-color="#6366f1"/>
                <stop offset="50%" stop-color="#8b5cf6"/>
                <stop offset="100%" stop-color="#d946ef"/>
              </linearGradient>
            </defs>
          </svg>
        </div>
        <h1 class="gradient-text">VENTEX AI</h1>
        <p class="tagline">Infinite 3D scenes. Zero cloud. Your GPU only.</p>
      </div>

      <!-- Activation Form -->
      <div class="activation-form">
        <h2>Activate Your License</h2>
        
        <div class="input-group">
          <Key :size="18" class="input-icon" />
          <input 
            v-model="licenseKey"
            type="text"
            placeholder="XXXX-XXXX-XXXX-XXXX"
            :disabled="isLoading"
            @keyup.enter="handleActivate"
          />
        </div>

        <p v-if="error" class="error-message">{{ error }}</p>

        <button 
          class="btn-primary"
          :disabled="isLoading"
          @click="handleActivate"
        >
          <span>Activate License</span>
          <ArrowRight :size="18" />
        </button>

        <div class="divider">
          <span>or</span>
        </div>

        <button 
          class="btn-secondary"
          :disabled="isLoading"
          @click="handleStartTrial"
        >
          <Sparkles :size="18" />
          <span>Start 14-Day Free Trial</span>
        </button>
      </div>

      <!-- Pricing Info -->
      <div class="pricing-info">
        <p>Don't have a license?</p>
        <a href="https://ventex.ai/pricing" target="_blank">View Pricing Plans →</a>
      </div>
    </div>
  </div>
</template>

<style scoped>
.activation-view {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 2rem;
  background: var(--gradient-glow), var(--color-bg-primary);
}

.activation-card {
  width: 100%;
  max-width: 440px;
  padding: 2.5rem;
  border-radius: 24px;
}

.logo-section {
  text-align: center;
  margin-bottom: 2rem;
}

.logo-icon {
  width: 72px;
  height: 72px;
  margin: 0 auto 1rem;
  padding: 12px;
  background: var(--color-bg-secondary);
  border: 1px solid var(--color-border);
  border-radius: 16px;
}

.logo-icon svg {
  width: 100%;
  height: 100%;
}

.logo-section h1 {
  font-size: 1.75rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  margin-bottom: 0.5rem;
}

.tagline {
  color: var(--color-text-secondary);
  font-size: 0.875rem;
}

.activation-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.activation-form h2 {
  font-size: 1.125rem;
  font-weight: 600;
  text-align: center;
  margin-bottom: 0.5rem;
}

.input-group {
  position: relative;
}

.input-icon {
  position: absolute;
  left: 1rem;
  top: 50%;
  transform: translateY(-50%);
  color: var(--color-text-muted);
}

.input-group input {
  width: 100%;
  padding: 1rem 1rem 1rem 3rem;
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: 12px;
  color: var(--color-text-primary);
  font-size: 1rem;
  font-family: monospace;
  text-transform: uppercase;
  letter-spacing: 0.1em;
}

.input-group input:focus {
  outline: none;
  border-color: var(--color-accent);
}

.input-group input::placeholder {
  color: var(--color-text-muted);
  text-transform: none;
  letter-spacing: normal;
  font-family: inherit;
}

.error-message {
  color: var(--color-error);
  font-size: 0.875rem;
  text-align: center;
}

.btn-primary {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 1rem;
  background: var(--gradient-primary);
  border: none;
  border-radius: 12px;
  color: white;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s, opacity 0.2s;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.divider {
  display: flex;
  align-items: center;
  gap: 1rem;
  color: var(--color-text-muted);
  font-size: 0.75rem;
}

.divider::before,
.divider::after {
  content: '';
  flex: 1;
  height: 1px;
  background: var(--color-border);
}

.btn-secondary {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 1rem;
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: 12px;
  color: var(--color-text-primary);
  font-size: 0.875rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-secondary:hover:not(:disabled) {
  background: var(--color-bg-hover);
  border-color: var(--color-accent);
}

.btn-secondary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.pricing-info {
  text-align: center;
  margin-top: 1.5rem;
  padding-top: 1.5rem;
  border-top: 1px solid var(--color-border);
}

.pricing-info p {
  color: var(--color-text-muted);
  font-size: 0.875rem;
  margin-bottom: 0.25rem;
}

.pricing-info a {
  color: var(--color-accent);
  text-decoration: none;
  font-size: 0.875rem;
  font-weight: 500;
}

.pricing-info a:hover {
  text-decoration: underline;
}
</style>
