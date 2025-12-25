import { ref, watch } from 'vue'

export interface PanelLayout {
  sidebar: {
    visible: boolean
    width: number
  }
  viewport: {
    visible: boolean
  }
  properties: {
    visible: boolean
    width: number
  }
  console: {
    visible: boolean
    height: number
  }
}

const DEFAULT_LAYOUT: PanelLayout = {
  sidebar: {
    visible: true,
    width: 280,
  },
  viewport: {
    visible: true,
  },
  properties: {
    visible: false,
    width: 300,
  },
  console: {
    visible: false,
    height: 200,
  },
}

const STORAGE_KEY = 'ventex-layout'

export function useLayout() {
  const layout = ref<PanelLayout>(loadLayout())

  // Load layout from localStorage
  function loadLayout(): PanelLayout {
    try {
      const saved = localStorage.getItem(STORAGE_KEY)
      if (saved) {
        const parsed = JSON.parse(saved) as PanelLayout
        // Validate and merge with defaults
        return {
          sidebar: { ...DEFAULT_LAYOUT.sidebar, ...parsed.sidebar },
          viewport: { ...DEFAULT_LAYOUT.viewport, ...parsed.viewport },
          properties: { ...DEFAULT_LAYOUT.properties, ...parsed.properties },
          console: { ...DEFAULT_LAYOUT.console, ...parsed.console },
        }
      }
    } catch (error) {
      console.error('Failed to load layout:', error)
    }
    return { ...DEFAULT_LAYOUT }
  }

  // Save layout to localStorage
  function saveLayout() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(layout.value))
    } catch (error) {
      console.error('Failed to save layout:', error)
    }
  }

  // Watch for changes and auto-save
  watch(
    layout,
    () => {
      saveLayout()
    },
    { deep: true }
  )

  // Toggle panel visibility
  function togglePanel(panel: keyof PanelLayout) {
    if (panel === 'sidebar') {
      layout.value.sidebar.visible = !layout.value.sidebar.visible
    } else if (panel === 'viewport') {
      layout.value.viewport.visible = !layout.value.viewport.visible
    } else if (panel === 'properties') {
      layout.value.properties.visible = !layout.value.properties.visible
    } else if (panel === 'console') {
      layout.value.console.visible = !layout.value.console.visible
    }
  }

  // Set panel width/height
  function setPanelSize(panel: keyof PanelLayout, size: number) {
    if (panel === 'sidebar') {
      layout.value.sidebar.width = Math.max(200, Math.min(500, size))
    } else if (panel === 'properties') {
      layout.value.properties.width = Math.max(200, Math.min(500, size))
    } else if (panel === 'console') {
      layout.value.console.height = Math.max(100, Math.min(600, size))
    }
  }

  // Reset to default layout
  function resetLayout() {
    layout.value = { ...DEFAULT_LAYOUT }
  }

  return {
    layout,
    togglePanel,
    setPanelSize,
    resetLayout,
    saveLayout,
    loadLayout,
  }
}

