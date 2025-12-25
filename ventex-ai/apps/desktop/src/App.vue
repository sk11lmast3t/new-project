<script setup lang="ts">
import { onMounted, onUnmounted, onErrorCaptured } from 'vue'
import { listen } from '@tauri-apps/api/event'
import { RouterView } from 'vue-router'
import { useAppStore } from './stores/app'
import AppLayout from './layouts/AppLayout.vue'
import ErrorBoundary from './components/ErrorBoundary.vue'

const appStore = useAppStore()

let unlisten: (() => void) | undefined

// Global error handler
onErrorCaptured((err, instance, info) => {
  console.error('Error captured:', err, info)
  // ErrorBoundary will handle displaying the error
  return true // Allow error to propagate to ErrorBoundary
})

onMounted(async () => {
  // Initialize app (non-blocking)
  appStore.initialize()

  // Listen for autosave ticks
  unlisten = await listen('autosave-tick', () => {
    appStore.autoSave()
  })
})

onUnmounted(() => {
  if (unlisten) {
    unlisten()
  }
})
</script>

<template>
  <ErrorBoundary />
  <AppLayout>
    <RouterView />
  </AppLayout>
</template>

<style>
#app {
  width: 100%;
  height: 100%;
}
</style>
