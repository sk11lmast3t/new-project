<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { Dockview, DockviewReact } from 'dockview-vue'
import { DockviewApi } from 'dockview-core'
import { useDockLayout } from '../composables/useDockLayout'
import { useAppStore } from '../stores/app'

// Components
import PromptPanel from '../components/panels/PromptPanel.vue'
import ViewportPanel from '../components/panels/ViewportPanel.vue'
import PropertiesPanel from '../components/panels/PropertiesPanel.vue'
import LogsPanel from '../components/panels/LogsPanel.vue'

const appStore = useAppStore()
const { initializeDockview, layoutState, resetLayout, isLayoutReady } = useDockLayout()

const dockviewRef = ref<InstanceType<typeof DockviewReact> | null>(null)

// Component map for dynamic rendering
const componentMap = {
  PromptPanel,
  ViewportPanel,
  PropertiesPanel,
  LogsPanel,
}

/**
 * Handle dockview initialization
 * Called when dockview component mounts
 */
function handleDockviewReady(api: DockviewApi) {
  initializeDockview(api)
  
  // Setup default layout if first time
  if (!layoutState.value.layout) {
    setupDefaultLayout(api)
  }
}

/**
 * Setup default IDE-grade layout
 * Left: Prompt | Center: Viewport | Right: Properties | Bottom: Logs
 */
function setupDefaultLayout(api: DockviewApi) {
  // This would be called by dockview to set up the initial layout
  // The actual layout is managed by dockview's internal state
}

/**
 * Handle panel close
 * Removes panel from layout but keeps component alive
 */
function handlePanelClose(panelId: string) {
  // Panel is removed from layout but component stays in DOM (via keep-alive)
  // This preserves GPU context for viewport
}

/**
 * Handle layout reset
 */
function handleResetLayout() {
  resetLayout()
  // Dockview will re-render with new layout
}

onMounted(() => {
  // Ensure viewport container is set for teleport
  const viewportContainer = document.querySelector('[data-viewport-container]')
  if (viewportContainer) {
    appStore.setViewportContainer(viewportContainer as HTMLElement)
  }
})
</script>

<template>
  <div class="dock-layout-container">
    <!-- Dockview Layout -->
    <DockviewReact
      ref="dockviewRef"
      class="dock-layout"
      :components="componentMap"
      :onReady="handleDockviewReady"
      :defaultLayout="{
        direction: 'horizontal',
        size: 100,
        groups: [
          {
            // Left panel: Prompt
            direction: 'vertical',
            size: 25,
            groups: [
              {
                data: { id: 'prompt-panel' },
                views: [{ id: 'prompt-panel', component: 'PromptPanel' }],
              },
            ],
          },
          {
            // Center panel: Viewport
            direction: 'vertical',
            size: 50,
            groups: [
              {
                data: { id: 'viewport-panel' },
                views: [{ id: 'viewport-panel', component: 'ViewportPanel' }],
              },
            ],
          },
          {
            // Right panel: Properties
            direction: 'vertical',
            size: 25,
            groups: [
              {
                data: { id: 'properties-panel' },
                views: [{ id: 'properties-panel', component: 'PropertiesPanel' }],
              },
              {
                data: { id: 'logs-panel' },
                views: [{ id: 'logs-panel', component: 'LogsPanel' }],
              },
            ],
          },
        ],
      }"
    />

    <!-- Viewport Container for Teleport -->
    <div
      data-viewport-container
      class="viewport-teleport-target"
      style="display: none"
    />

    <!-- Layout Controls (Top-right corner) -->
    <div v-if="isLayoutReady" class="layout-controls">
      <button
        class="layout-btn"
        title="Reset layout to defaults"
        @click="handleResetLayout"
      >
        <svg
          width="16"
          height="16"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
        >
          <path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8" />
          <path d="M21 3v5h-5" />
          <path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16" />
          <path d="M3 21v-5h5" />
        </svg>
      </button>
    </div>
  </div>
</template>

<style scoped>
.dock-layout-container {
  position: relative;
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  background: var(--color-bg-primary);
  overflow: hidden;
}

.dock-layout {
  flex: 1;
  width: 100%;
  height: 100%;
}

.viewport-teleport-target {
  position: absolute;
  inset: 0;
  pointer-events: none;
}

.layout-controls {
  position: absolute;
  top: 8px;
  right: 8px;
  display: flex;
  gap: 4px;
  z-index: 1000;
  background: var(--color-bg-secondary);
  border: 1px solid var(--color-border);
  border-radius: 6px;
  padding: 4px;
}

.layout-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  background: transparent;
  border: none;
  border-radius: 4px;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all 0.2s;
}

.layout-btn:hover {
  background: var(--color-bg-hover);
  color: var(--color-text-primary);
}

.layout-btn:active {
  transform: scale(0.95);
}

/* Dockview styling */
:deep(.dockview) {
  background: var(--color-bg-primary);
  color: var(--color-text-primary);
}

:deep(.dockview-panel) {
  background: var(--color-bg-secondary);
  border: 1px solid var(--color-border);
}

:deep(.dockview-panel-header) {
  background: var(--color-bg-tertiary);
  border-bottom: 1px solid var(--color-border);
  padding: 8px 12px;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--color-text-primary);
}

:deep(.dockview-panel-content) {
  background: var(--color-bg-secondary);
  overflow: auto;
}

:deep(.dockview-splitview-separator) {
  background: var(--color-border);
  width: 1px;
  height: 1px;
}

:deep(.dockview-splitview-separator:hover) {
  background: var(--color-accent);
}
</style>
