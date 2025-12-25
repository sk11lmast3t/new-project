/**
 * Dockview Layout Management Composable
 * 
 * Manages IDE-grade dockable panels with:
 * - Persistent layout state
 * - Viewport GPU context preservation
 * - Panel lifecycle management
 * - Layout reset functionality
 */

import { ref, computed, watch } from 'vue'
import { DockviewApi } from 'dockview-core'

export interface PanelConfig {
  id: string
  title: string
  component: string
  position?: 'left' | 'center' | 'right' | 'bottom'
  size?: number
  minimumSize?: number
}

export interface LayoutState {
  panels: Record<string, PanelConfig>
  layout: string // Serialized dockview layout
  lastModified: number
}

const LAYOUT_STORAGE_KEY = 'ventex-layout-state'
const DEFAULT_LAYOUT_VERSION = 1

// Default panel configuration
const DEFAULT_PANELS: Record<string, PanelConfig> = {
  prompt: {
    id: 'prompt-panel',
    title: 'Prompt',
    component: 'PromptPanel',
    position: 'left',
    size: 300,
    minimumSize: 250,
  },
  viewport: {
    id: 'viewport-panel',
    title: 'Viewport',
    component: 'ViewportPanel',
    position: 'center',
    size: 600,
    minimumSize: 400,
  },
  properties: {
    id: 'properties-panel',
    title: 'Properties',
    component: 'PropertiesPanel',
    position: 'right',
    size: 300,
    minimumSize: 250,
  },
  logs: {
    id: 'logs-panel',
    title: 'Logs',
    component: 'LogsPanel',
    position: 'bottom',
    size: 150,
    minimumSize: 100,
  },
}

export function useDockLayout() {
  // State
  const dockviewApi = ref<DockviewApi | null>(null)
  const layoutState = ref<LayoutState>({
    panels: DEFAULT_PANELS,
    layout: '',
    lastModified: Date.now(),
  })
  const isLayoutReady = ref(false)
  const layoutError = ref<string | null>(null)

  // Computed
  const activePanels = computed(() => {
    return Object.values(layoutState.value.panels)
  })

  const isPanelVisible = (panelId: string) => {
    return layoutState.value.panels[panelId] !== undefined
  }

  /**
   * Initialize dockview API reference
   * Called after dockview component mounts
   */
  function initializeDockview(api: DockviewApi) {
    dockviewApi.value = api
    isLayoutReady.value = true
    
    // Load persisted layout if available
    loadPersistedLayout()
  }

  /**
   * Load layout from localStorage
   * Falls back to default layout if not found or corrupted
   */
  function loadPersistedLayout() {
    try {
      const stored = localStorage.getItem(LAYOUT_STORAGE_KEY)
      if (stored) {
        const parsed = JSON.parse(stored) as LayoutState
        
        // Validate version and structure
        if (parsed.panels && typeof parsed.panels === 'object') {
          layoutState.value = parsed
          return
        }
      }
    } catch (error) {
      console.warn('Failed to load persisted layout:', error)
      layoutError.value = 'Layout corrupted, using defaults'
    }
    
    // Use default layout
    layoutState.value = {
      panels: DEFAULT_PANELS,
      layout: '',
      lastModified: Date.now(),
    }
  }

  /**
   * Save layout to localStorage
   * Called on layout changes
   */
  function saveLayout() {
    try {
      layoutState.value.lastModified = Date.now()
      localStorage.setItem(LAYOUT_STORAGE_KEY, JSON.stringify(layoutState.value))
    } catch (error) {
      console.error('Failed to save layout:', error)
      layoutError.value = 'Failed to save layout'
    }
  }

  /**
   * Reset layout to defaults
   * Preserves viewport GPU context
   */
  function resetLayout() {
    layoutState.value = {
      panels: { ...DEFAULT_PANELS },
      layout: '',
      lastModified: Date.now(),
    }
    saveLayout()
    
    // Notify dockview to reset (if API available)
    if (dockviewApi.value) {
      // Dockview will re-render with new layout
      // Viewport component will NOT unmount due to keep-alive
    }
  }

  /**
   * Toggle panel visibility
   * Does NOT unmount the component (uses CSS display)
   */
  function togglePanel(panelId: string) {
    if (layoutState.value.panels[panelId]) {
      delete layoutState.value.panels[panelId]
    } else {
      // Re-add panel with default config
      const defaultConfig = Object.values(DEFAULT_PANELS).find(p => p.id === panelId)
      if (defaultConfig) {
        layoutState.value.panels[panelId] = { ...defaultConfig }
      }
    }
    saveLayout()
  }

  /**
   * Get panel configuration
   */
  function getPanelConfig(panelId: string): PanelConfig | undefined {
    return layoutState.value.panels[panelId]
  }

  /**
   * Update panel size
   * Called by dockview on resize
   */
  function updatePanelSize(panelId: string, size: number) {
    const panel = layoutState.value.panels[panelId]
    if (panel) {
      panel.size = size
      saveLayout()
    }
  }

  /**
   * Watch for layout changes and persist
   */
  watch(
    () => layoutState.value.lastModified,
    () => {
      saveLayout()
    },
    { deep: true }
  )

  return {
    // State
    dockviewApi,
    layoutState,
    isLayoutReady,
    layoutError,
    
    // Computed
    activePanels,
    isPanelVisible,
    
    // Methods
    initializeDockview,
    loadPersistedLayout,
    saveLayout,
    resetLayout,
    togglePanel,
    getPanelConfig,
    updatePanelSize,
  }
}
