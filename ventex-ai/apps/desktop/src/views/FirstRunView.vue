<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { invoke } from '@tauri-apps/api/core'
import { CheckCircle, XCircle, AlertCircle, Loader } from 'lucide-vue-next'

const router = useRouter()

const currentStep = ref(1)
const totalSteps = 4

const systemCheck = ref<any>(null)
const licenseKey = ref('')
const blenderDetected = ref(false)
const blenderInfo = ref<any>(null)
const isLoading = ref(false)
const error = ref<string | null>(null)

async function loadSystemCheck() {
  try {
    systemCheck.value = await invoke('get_system_check')
  } catch (e) {
    error.value = String(e)
  }
}

async function checkBlender() {
  try {
    blenderInfo.value = await invoke('detect_blender')
    blenderDetected.value = blenderInfo.value.installed
  } catch (e) {
    console.error('Failed to detect Blender:', e)
  }
}

async function activateLicense() {
  if (!licenseKey.value.trim()) {
    error.value = 'Please enter a license key'
    return
  }

  isLoading.value = true
  error.value = null

  try {
    await invoke('activate_license', { licenseKey: licenseKey.value })
    nextStep()
  } catch (e) {
    error.value = String(e)
  } finally {
    isLoading.value = false
  }
}

async function startTrial() {
  isLoading.value = true
  error.value = null

  try {
    await invoke('start_trial')
    nextStep()
  } catch (e) {
    error.value = String(e)
  } finally {
    isLoading.value = false
  }
}

function nextStep() {
  if (currentStep.value < totalSteps) {
    currentStep.value++
  } else {
    completeSetup()
  }
}

function prevStep() {
  if (currentStep.value > 1) {
    currentStep.value--
  }
}

function completeSetup() {
  router.push('/')
}

onMounted(async () => {
  await loadSystemCheck()
  await checkBlender()
})
</script>

<template>
  <div class="first-run-view">
    <div class="wizard-container">
      <!-- Progress indicator -->
      <div class="progress-bar">
        <div 
          class="progress-fill" 
          :style="{ width: `${(currentStep / totalSteps) * 100}%` }"
        ></div>
      </div>

      <!-- Step 1: Welcome -->
      <div v-if="currentStep === 1" class="wizard-step">
        <h1>Welcome to VENTEX AI</h1>
        <p class="subtitle">Let's get you set up in just a few steps</p>
        
        <div class="welcome-content">
          <div class="feature-list">
            <div class="feature-item">
              <CheckCircle :size="20" />
              <span>Generate 3D objects from text prompts</span>
            </div>
            <div class="feature-item">
              <CheckCircle :size="20" />
              <span>Offline-first architecture for privacy</span>
            </div>
            <div class="feature-item">
              <CheckCircle :size="20" />
              <span>Professional-grade Blender integration</span>
            </div>
          </div>
        </div>

        <div class="wizard-actions">
          <button class="btn-primary" @click="nextStep">Get Started</button>
        </div>
      </div>

      <!-- Step 2: System Check -->
      <div v-if="currentStep === 2" class="wizard-step">
        <h2>System Requirements</h2>
        <p class="subtitle">Checking your system configuration...</p>

        <div v-if="systemCheck" class="system-check-results">
          <div class="check-item" :class="{ pass: systemCheck.gpu_available, fail: !systemCheck.gpu_available }">
            <CheckCircle v-if="systemCheck.gpu_available" :size="20" />
            <XCircle v-else :size="20" />
            <div class="check-details">
              <div class="check-label">GPU Detection</div>
              <div class="check-value">
                {{ systemCheck.gpu_available ? systemCheck.gpu_name || 'GPU Found' : 'No GPU Detected' }}
              </div>
            </div>
          </div>

          <div class="check-item" :class="{ pass: systemCheck.min_vram_met, warn: !systemCheck.min_vram_met }">
            <CheckCircle v-if="systemCheck.min_vram_met" :size="20" />
            <AlertCircle v-else :size="20" />
            <div class="check-details">
              <div class="check-label">VRAM</div>
              <div class="check-value">
                {{ systemCheck.vram_mb ? `${Math.round(systemCheck.vram_mb / 1024)}GB` : 'Unknown' }}
                <span v-if="!systemCheck.min_vram_met" class="warning-text">(Recommended: 16GB+)</span>
              </div>
            </div>
          </div>

          <div class="check-item" :class="{ pass: systemCheck.python_available }">
            <CheckCircle v-if="systemCheck.python_available" :size="20" />
            <XCircle v-else :size="20" />
            <div class="check-details">
              <div class="check-label">Python Runtime</div>
              <div class="check-value">
                {{ systemCheck.python_available ? 'Available' : 'Not Found' }}
              </div>
            </div>
          </div>
        </div>

        <div v-if="!systemCheck" class="loading-state">
          <Loader class="spinner" :size="24" />
          <p>Checking system...</p>
        </div>

        <div class="wizard-actions">
          <button class="btn-secondary" @click="prevStep">Back</button>
          <button class="btn-primary" @click="nextStep">Continue</button>
        </div>
      </div>

      <!-- Step 3: License -->
      <div v-if="currentStep === 3" class="wizard-step">
        <h2>License Activation</h2>
        <p class="subtitle">Activate your license or start a free trial</p>

        <div class="license-options">
          <div class="license-option">
            <h3>Activate License</h3>
            <input 
              v-model="licenseKey" 
              type="text" 
              placeholder="XXXX-XXXX-XXXX-XXXX"
              class="license-input"
            />
            <button 
              class="btn-primary" 
              @click="activateLicense"
              :disabled="isLoading || !licenseKey.trim()"
            >
              <Loader v-if="isLoading" class="spinner" :size="16" />
              <span v-else>Activate</span>
            </button>
          </div>

          <div class="divider">OR</div>

          <div class="license-option">
            <h3>Start Free Trial</h3>
            <p class="trial-info">7 days free trial, no credit card required</p>
            <button 
              class="btn-secondary" 
              @click="startTrial"
              :disabled="isLoading"
            >
              <Loader v-if="isLoading" class="spinner" :size="16" />
              <span v-else>Start Trial</span>
            </button>
          </div>
        </div>

        <div v-if="error" class="error-message">
          {{ error }}
        </div>

        <div class="wizard-actions">
          <button class="btn-secondary" @click="prevStep">Back</button>
          <button class="btn-secondary" @click="nextStep">Skip for Now</button>
        </div>
      </div>

      <!-- Step 4: Blender (Optional) -->
      <div v-if="currentStep === 4" class="wizard-step">
        <h2>Blender Integration</h2>
        <p class="subtitle">Optional: Set up Blender for seamless export</p>

        <div v-if="blenderDetected" class="blender-detected">
          <CheckCircle :size="24" />
          <div>
            <h3>Blender Detected!</h3>
            <p v-if="blenderInfo?.version">Version {{ blenderInfo.version }}</p>
            <p v-if="blenderInfo?.executable_path">{{ blenderInfo.executable_path }}</p>
          </div>
        </div>

        <div v-else class="blender-not-found">
          <AlertCircle :size="24" />
          <div>
            <h3>Blender Not Found</h3>
            <p>You can install Blender later and export assets manually.</p>
            <a href="https://www.blender.org/download/" target="_blank" class="link">
              Download Blender
            </a>
          </div>
        </div>

        <div class="wizard-actions">
          <button class="btn-secondary" @click="prevStep">Back</button>
          <button class="btn-primary" @click="completeSetup">Complete Setup</button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.first-run-view {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-bg-primary);
  padding: 2rem;
}

.wizard-container {
  max-width: 600px;
  width: 100%;
  background: var(--color-bg-secondary);
  border: 1px solid var(--color-border);
  border-radius: 12px;
  padding: 2rem;
}

.progress-bar {
  width: 100%;
  height: 4px;
  background: var(--color-bg-tertiary);
  border-radius: 2px;
  margin-bottom: 2rem;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: var(--gradient-primary);
  transition: width 0.3s ease;
}

.wizard-step h1,
.wizard-step h2 {
  margin: 0 0 0.5rem 0;
  color: var(--color-text-primary);
}

.subtitle {
  color: var(--color-text-secondary);
  margin-bottom: 2rem;
}

.welcome-content {
  margin: 2rem 0;
}

.feature-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  color: var(--color-text-secondary);
}

.system-check-results {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin: 2rem 0;
}

.check-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: var(--color-bg-tertiary);
  border-radius: 8px;
  border: 1px solid var(--color-border);
}

.check-item.pass {
  border-color: var(--color-success);
}

.check-item.fail {
  border-color: var(--color-error);
}

.check-item.warn {
  border-color: var(--color-warning);
}

.check-details {
  flex: 1;
}

.check-label {
  font-weight: 500;
  color: var(--color-text-primary);
  margin-bottom: 0.25rem;
}

.check-value {
  color: var(--color-text-secondary);
  font-size: 0.875rem;
}

.warning-text {
  color: var(--color-warning);
}

.license-options {
  margin: 2rem 0;
}

.license-option {
  padding: 1.5rem;
  background: var(--color-bg-tertiary);
  border-radius: 8px;
  margin-bottom: 1rem;
}

.license-input {
  width: 100%;
  padding: 0.75rem;
  background: var(--color-bg-primary);
  border: 1px solid var(--color-border);
  border-radius: 6px;
  color: var(--color-text-primary);
  margin: 1rem 0;
  font-family: monospace;
}

.divider {
  text-align: center;
  color: var(--color-text-muted);
  margin: 1rem 0;
  position: relative;
}

.divider::before,
.divider::after {
  content: '';
  position: absolute;
  top: 50%;
  width: 40%;
  height: 1px;
  background: var(--color-border);
}

.divider::before {
  left: 0;
}

.divider::after {
  right: 0;
}

.trial-info {
  color: var(--color-text-secondary);
  font-size: 0.875rem;
  margin: 0.5rem 0 1rem 0;
}

.blender-detected,
.blender-not-found {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  padding: 1.5rem;
  background: var(--color-bg-tertiary);
  border-radius: 8px;
  margin: 2rem 0;
}

.blender-detected {
  border: 1px solid var(--color-success);
}

.blender-not-found {
  border: 1px solid var(--color-border);
}

.wizard-actions {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
  margin-top: 2rem;
}

.btn-primary,
.btn-secondary {
  padding: 0.75rem 1.5rem;
  border-radius: 6px;
  font-weight: 500;
  cursor: pointer;
  border: none;
  display: flex;
  align-items: center;
  gap: 0.5rem;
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

.btn-primary:disabled,
.btn-secondary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.error-message {
  padding: 1rem;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid var(--color-error);
  border-radius: 6px;
  color: var(--color-error);
  margin: 1rem 0;
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
  padding: 2rem;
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

.link {
  color: var(--color-accent);
  text-decoration: none;
}

.link:hover {
  text-decoration: underline;
}
</style>

