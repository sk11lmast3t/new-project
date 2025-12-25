<script setup lang="ts">
import { computed } from 'vue'
import { useAppStore } from '../../stores/app'
import { ChevronDown, Download, Trash2 } from 'lucide-vue-next'

const appStore = useAppStore()

const selectedAsset = computed(() => appStore.selectedAsset)

async function handleExportToBlender() {
  if (!selectedAsset.value) return
  
  try {
    const result = await appStore.exportToBlender('.')
    console.log('Export result:', result)
  } catch (error) {
    console.error('Export failed:', error)
  }
}

function handleDeleteAsset() {
  if (selectedAsset.value) {
    appStore.deleteAsset(selectedAsset.value.id)
  }
}
</script>

<template>
  <div class="properties-panel">
    <div class="panel-content">
      <!-- Scene Objects (Outliner) -->
      <div class="section">
        <div class="section-header">
          <span>Scene Objects</span>
        </div>
        
        <div class="outliner">
          <div v-if="appStore.assets.length === 0" class="empty-state">
            <p>No objects in scene</p>
            <p class="hint">Generate a 3D model to add objects</p>
          </div>
          
          <div v-else class="object-list">
            <div
              v-for="asset in appStore.assets"
              :key="asset.id"
              class="object-item"
              :class="{ selected: asset.id === appStore.selectedAssetId }"
              @click="appStore.selectAsset(asset.id)"
            >
              <div class="object-icon">📦</div>
              <div class="object-info">
                <div class="object-name">{{ asset.name }}</div>
                <div class="object-meta">{{ asset.prompt.slice(0, 40) }}...</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Selected Object Properties -->
      <div v-if="selectedAsset" class="section">
        <div class="section-header">
          <span>Properties</span>
        </div>
        
        <div class="properties-list">
          <!-- Position -->
          <div class="property-group">
            <label class="property-label">Position</label>
            <div class="property-values">
              <input
                type="number"
                :value="selectedAsset.position[0]"
                placeholder="X"
                class="property-input"
                step="0.1"
              />
              <input
                type="number"
                :value="selectedAsset.position[1]"
                placeholder="Y"
                class="property-input"
                step="0.1"
              />
              <input
                type="number"
                :value="selectedAsset.position[2]"
                placeholder="Z"
                class="property-input"
                step="0.1"
              />
            </div>
          </div>

          <!-- Scale -->
          <div class="property-group">
            <label class="property-label">Scale</label>
            <div class="property-values">
              <input
                type="number"
                :value="selectedAsset.scale[0]"
                placeholder="X"
                class="property-input"
                step="0.1"
              />
              <input
                type="number"
                :value="selectedAsset.scale[1]"
                placeholder="Y"
                class="property-input"
                step="0.1"
              />
              <input
                type="number"
                :value="selectedAsset.scale[2]"
                placeholder="Z"
                class="property-input"
                step="0.1"
              />
            </div>
          </div>

          <!-- Metadata -->
          <div class="property-group">
            <label class="property-label">Created</label>
            <div class="property-value">
              {{ new Date(selectedAsset.created_at).toLocaleString() }}
            </div>
          </div>
        </div>
      </div>

      <!-- Export Options -->
      <div v-if="selectedAsset" class="section">
        <div class="section-header">
          <span>Export</span>
        </div>
        
        <div class="export-buttons">
          <button class="export-btn primary" @click="handleExportToBlender">
            <Download :size="16" />
            <span>Send to Blender</span>
          </button>
          
          <button class="export-btn danger" @click="handleDeleteAsset">
            <Trash2 :size="16" />
            <span>Delete</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.properties-panel {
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
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  color: var(--color-text-secondary);
  letter-spacing: 0.05em;
}

.outliner {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: 6px;
  overflow: hidden;
  max-height: 200px;
  overflow-y: auto;
}

.empty-state {
  padding: 1rem;
  text-align: center;
  color: var(--color-text-muted);
  font-size: 0.875rem;
}

.empty-state p {
  margin: 0.25rem 0;
}

.hint {
  font-size: 0.75rem;
  color: var(--color-text-muted);
  opacity: 0.7;
}

.object-list {
  display: flex;
  flex-direction: column;
}

.object-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem;
  cursor: pointer;
  transition: background 0.2s;
  border-bottom: 1px solid var(--color-border);
}

.object-item:last-child {
  border-bottom: none;
}

.object-item:hover {
  background: var(--color-bg-hover);
}

.object-item.selected {
  background: var(--color-accent);
  color: white;
}

.object-icon {
  font-size: 1.25rem;
  flex-shrink: 0;
}

.object-info {
  flex: 1;
  min-width: 0;
}

.object-name {
  font-size: 0.875rem;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.object-meta {
  font-size: 0.75rem;
  color: var(--color-text-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.object-item.selected .object-meta {
  color: rgba(255, 255, 255, 0.7);
}

.properties-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.property-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.property-label {
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  color: var(--color-text-secondary);
}

.property-values {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0.5rem;
}

.property-input {
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: 4px;
  padding: 0.5rem;
  color: var(--color-text-primary);
  font-size: 0.75rem;
  font-family: monospace;
}

.property-input:focus {
  outline: none;
  border-color: var(--color-accent);
}

.property-value {
  font-size: 0.875rem;
  color: var(--color-text-secondary);
  font-family: monospace;
}

.export-buttons {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.export-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 0.75rem;
  border: none;
  border-radius: 6px;
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
}

.export-btn.primary {
  background: var(--gradient-primary);
  color: white;
}

.export-btn.primary:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
}

.export-btn.danger {
  background: var(--color-bg-tertiary);
  color: var(--color-error);
  border: 1px solid var(--color-error);
}

.export-btn.danger:hover {
  background: var(--color-error);
  color: white;
}
</style>
