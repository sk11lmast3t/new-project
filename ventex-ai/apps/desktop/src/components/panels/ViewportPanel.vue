<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { useAppStore } from '../../stores/app'
import Viewport3D from '../Viewport3D.vue'

const appStore = useAppStore()
const containerRef = ref<HTMLElement | null>(null)

/**
 * CRITICAL: Viewport must NEVER unmount
 * 
 * This component uses keep-alive at the parent level to ensure:
 * 1. GPU context persists across layout changes
 * 2. Three.js scene state is preserved
 * 3. Camera and controls state is maintained
 * 
 * The viewport is rendered once and reused, never destroyed/recreated.
 */

onMounted(() => {
  if (containerRef.value) {
    appStore.setViewportContainer(containerRef.value)
  }
})

onBeforeUnmount(() => {
  // IMPORTANT: Do NOT clean up GPU resources here
  // The component will be kept alive by parent keep-alive
  // Only clean up if app is actually closing
})
</script>

<template>
  <div class="viewport-panel">
    <!-- Viewport Container - GPU context preserved -->
    <div ref="containerRef" class="viewport-container">
      <Viewport3D />
    </div>

    <!-- Viewport Info Overlay (optional) -->
    <div class="viewport-info">
      <div class="info-item">
        <span class="label">Objects:</span>
        <span class="value">{{ appStore.assets.length }}</span>
      </div>
      <div class="info-item">
        <span class="label">Selected:</span>
        <span class="value">{{ appStore.selectedAsset?.name || 'None' }}</span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.viewport-panel {
  position: relative;
  width: 100%;
  height: 100%;
  background: #0a0a0f;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.viewport-container {
  flex: 1;
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

.viewport-info {
  position: absolute;
  bottom: 12px;
  left: 12px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  background: rgba(0, 0, 0, 0.6);
  border: 1px solid var(--color-border);
  border-radius: 6px;
  padding: 8px 12px;
  font-size: 0.75rem;
  color: var(--color-text-secondary);
  backdrop-filter: blur(8px);
  pointer-events: none;
}

.info-item {
  display: flex;
  gap: 8px;
  align-items: center;
}

.label {
  font-weight: 600;
  color: var(--color-text-muted);
}

.value {
  color: var(--color-accent);
  font-family: monospace;
}
</style>
