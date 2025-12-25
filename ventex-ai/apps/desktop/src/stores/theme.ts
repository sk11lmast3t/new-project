import { defineStore } from 'pinia'
import { ref, watch } from 'vue'

export type Theme = 'light' | 'dark'

export const useThemeStore = defineStore('theme', () => {
  const theme = ref<Theme>('dark')

  // Load theme from localStorage on initialization
  function loadTheme() {
    const saved = localStorage.getItem('ventex-theme') as Theme | null
    if (saved === 'light' || saved === 'dark') {
      theme.value = saved
    } else {
      // Default to dark theme
      theme.value = 'dark'
    }
    applyTheme(theme.value)
  }

  // Apply theme to document
  function applyTheme(newTheme: Theme) {
    document.documentElement.setAttribute('data-theme', newTheme)
    document.documentElement.classList.toggle('light-theme', newTheme === 'light')
    document.documentElement.classList.toggle('dark-theme', newTheme === 'dark')
  }

  // Toggle between light and dark
  function toggleTheme() {
    theme.value = theme.value === 'dark' ? 'light' : 'dark'
    applyTheme(theme.value)
    saveTheme(theme.value)
  }

  // Set specific theme
  function setTheme(newTheme: Theme) {
    theme.value = newTheme
    applyTheme(newTheme)
    saveTheme(newTheme)
  }

  // Save theme to localStorage
  function saveTheme(newTheme: Theme) {
    localStorage.setItem('ventex-theme', newTheme)
  }

  // Watch for theme changes and apply immediately
  watch(theme, (newTheme) => {
    applyTheme(newTheme)
  })

  // Initialize theme on store creation
  loadTheme()

  return {
    theme,
    toggleTheme,
    setTheme,
    loadTheme,
  }
})

