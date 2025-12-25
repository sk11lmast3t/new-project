<script setup lang="ts">
import { ref } from 'vue'
import { useAppStore } from '../../stores/app'
import { Loader2, X, Plus, Image as ImageIcon, Sparkles } from 'lucide-vue-next'
import { open } from '@tauri-apps/plugin-dialog'

const appStore = useAppStore()
const isExpandedRefs = ref(false)

async function handleAddImage() {
  const selected = await open({
    multiple: true,
    filters: [{ name: 'Images', extensions: ['png', 'jpg', 'jpeg', 'webp'] }],
  })
  
  if (selected) {
    const paths = Array.isArray(selected) ? selected : [selected]
    paths.forEach(p => appStore.addReferenceImage(p))
  }
}

function handleSubmit() {
  if (appStore.promptText.trim() && !appStore.isGenerating) {
    appStore.generate()
  }
}

function handleKeydown(e: KeyboardEvent) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    handleSubmit()
  }
}
</script>

<template>
  <div class="panel prompt-panel">
    <div class="panel-content">
      <!-- Prompt Input Section -->
      <div class="section">
        <div class="section-header">
          <Sparkles :size="16" class="icon-accent" />
          <span>Prompt</span>
        </div>
        <div class="prompt-input-container">
          <textarea
            v-model="appStore.promptText"
            placeholder="Describe the 3D object..."
            :disabled="!!appStore.isGenerating"
            @keydown="handleKeydown"
            class="prompt-textarea"
          ></textarea>
          <button 
            class="generate-btn"
            :disabled="!appStore.promptText.trim() || !!appStore.isGenerating"
            @click="handleSubmit"
          >
            <Loader2 v-if="appStore.isGenerating" :size="16" class="spinning" />
            <span v-else>Generate</span>
          </button>
        </div>
      </div>

      <!-- Generation Settings -->
      <div class="section">
        <div class="section-title">Settings</div>
        
        <div class="setting-row">
          <label>Quality</label>
          <div class="slider-container">
            <input 
              type="range" 
              v-model.number="appStore.generationQuality" 
              min="0.1" 
              max="1.0" 
              step="0.1"
              :disabled="!!appStore.isGenerating"
            />
            <span class="value-display">{{ appStore.generationQuality }}</span>
          </div>
        </div>

        <div class="setting-row">
          <label>Textures</label>
          <label class="switch">
            <input 
              type="checkbox" 
              v-model="appStore.generateTextures"
              :disabled="!!appStore.isGenerating"
            />
            <span class="slider round"></span>
          </label>
        </div>

        <div class="setting-row" v-if="appStore.generateTextures">
          <label>Resolution</label>
          <select v-model.number="appStore.textureResolution" :disabled="!!appStore.isGenerating">
            <option :value="512">512</option>
            <option :value="1024">1024</option>
            <option :value="2048">2048</option>
          </select>
        </div>
      </div>

      <!-- Reference Images -->
      <div class="section">
        <div class="section-header clickable" @click="isExpandedRefs = !isExpandedRefs">
          <div class="flex-row">
            <ImageIcon :size="16" />
            <span>Reference Images ({{ appStore.referenceImages.length }})</span>
          </div>
          <button class="icon-btn" @click.stop="handleAddImage" title="Add Image">
            <Plus :size="14" />
          </button>
        </div>
        
        <div v-if="isExpandedRefs || appStore.referenceImages.length > 0" class="ref-list">
          <div 
            v-for="img in appStore.referenceImages" 
            :key="img"
            class="ref-item"
          >
            <div class="ref-icon">📷</div>
            <span class="ref-name" :title="img">{{ img.split(/[/\\]/).pop() }}</span>
            <button class="icon-btn delete" @click="appStore.removeReferenceImage(img)">
              <X :size="12" />
            </button>
          </div>
          <div v-if="appStore.referenceImages.length === 0" class="empty-refs">
            No reference images
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.panel {
  height: 100%;
  overflow-y: auto;
  background: var(--color-bg-secondary);
  color: var(--color-text-primary);
}

.panel-content {
  padding: 1rem;
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.section {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  color: var(--color-text-secondary);
  letter-spacing: 0.05em;
}

.section-title {
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    color: var(--color-text-secondary);
    margin-top: 0.5rem;
}

.clickable {
  cursor: pointer;
}

.clickable:hover {
  color: var(--color-text-primary);
}

.flex-row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.icon-accent {
  color: var(--color-accent);
}

.prompt-input-container {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.prompt-textarea {
  width: 100%;
  min-height: 100px;
  max-height: 200px;
  resize: vertical;
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  padding: 0.75rem;
  color: var(--color-text-primary);
  font-family: inherit;
  font-size: 0.875rem;
  line-height: 1.5;
}

.prompt-textarea:focus {
  outline: none;
  border-color: var(--color-accent);
}

.generate-btn {
  width: 100%;
  padding: 0.75rem;
  background: var(--gradient-primary);
  border: none;
  border-radius: 8px;
  color: white;
  font-weight: 600;
  font-size: 0.875rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform 0.2s, opacity 0.2s;
}

.generate-btn:hover:not(:disabled) {
  transform: translateY(-1px);
}

.generate-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.spinning {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.setting-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 0.875rem;
}

.slider-container {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex: 1;
  max-width: 60%;
}

.slider-container input {
  flex: 1;
}

.value-display {
  font-family: monospace;
  font-size: 0.75rem;
  color: var(--color-text-secondary);
  width: 24px;
  text-align: right;
}

select {
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: 4px;
  color: var(--color-text-primary);
  padding: 0.25rem 0.5rem;
  font-size: 0.875rem;
}

/* Switch Styles */
.switch {
  position: relative;
  display: inline-block;
  width: 36px;
  height: 20px;
}

.switch input {
  opacity: 0;
  width: 0;
  height: 0;
}

.slider {
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: var(--color-bg-tertiary);
  transition: .4s;
}

.slider:before {
  position: absolute;
  content: "";
  height: 16px;
  width: 16px;
  left: 2px;
  bottom: 2px;
  background-color: var(--color-text-muted);
  transition: .4s;
}

input:checked + .slider {
  background-color: var(--color-accent);
}

input:checked + .slider:before {
  transform: translateX(16px);
  background-color: white;
}

.slider.round {
  border-radius: 20px;
}

.slider.round:before {
  border-radius: 50%;
}

/* Reference List */
.ref-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.ref-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem;
  background: var(--color-bg-tertiary);
  border-radius: 6px;
  font-size: 0.8125rem;
}

.ref-name {
  flex: 1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  color: var(--color-text-secondary);
}

.icon-btn {
  background: none;
  border: none;
  color: var(--color-text-muted);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 2px;
  border-radius: 4px;
}

.icon-btn:hover {
  background: var(--color-bg-hover);
  color: var(--color-text-primary);
}

.icon-btn.delete:hover {
  color: var(--color-error);
}

.empty-refs {
  font-size: 0.75rem;
  color: var(--color-text-muted);
  text-align: center;
  padding: 0.5rem;
  border: 1px dashed var(--color-border);
  border-radius: 6px;
}
</style>
