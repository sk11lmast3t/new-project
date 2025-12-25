<script setup lang="ts">
import { computed } from 'vue'
import { useAppStore } from '../stores/app'
import { useRouter } from 'vue-router'
import Sidebar from '../components/Sidebar.vue'
import StatusBar from '../components/StatusBar.vue'
import LoadingOverlay from '../components/LoadingOverlay.vue'

const appStore = useAppStore()
const router = useRouter()

const showContent = computed(() => {
  // Show activation screen if not licensed (but only after license status is loaded)
  if (appStore.startupState === 'ready' && !appStore.isLicensed) {
    return false
  }
  return true
})

// Redirect to activation if not licensed (only after initialization completes)
if (appStore.startupState === 'ready' && !appStore.isLicensed) {
  router.push('/activation')
}
</script>

<template>
  <div class="app-layout">
    <!-- Loading overlay -->
    <LoadingOverlay v-if="appStore.isLoading" />
    
    <!-- Main layout - show immediately, data loads in background -->
    <template>
      <!-- Sidebar -->
      <Sidebar v-if="appStore.sidebarVisible && showContent && appStore.startupState !== 'uninitialized'" />
      
      <!-- Main content area -->
      <main class="main-content">
        <slot />
      </main>
    </template>
    
    <!-- Initial loading state - only show if truly not started -->
    <div v-if="appStore.startupState === 'uninitialized'" class="initial-loading">
      <div class="loading-logo">
        <div class="logo-icon animate-pulse-glow">
          <svg viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M24 4L44 14V34L24 44L4 34V14L24 4Z" stroke="url(#gradient)" stroke-width="2" fill="none"/>
            <path d="M24 4L24 44" stroke="url(#gradient)" stroke-width="2"/>
            <path d="M4 14L44 34" stroke="url(#gradient)" stroke-width="1.5" opacity="0.5"/>
            <path d="M44 14L4 34" stroke="url(#gradient)" stroke-width="1.5" opacity="0.5"/>
            <defs>
              <linearGradient id="gradient" x1="4" y1="4" x2="44" y2="44">
                <stop offset="0%" stop-color="#6366f1"/>
                <stop offset="50%" stop-color="#8b5cf6"/>
                <stop offset="100%" stop-color="#d946ef"/>
              </linearGradient>
            </defs>
          </svg>
        </div>
        <h1 class="gradient-text">VENTEX AI</h1>
        <p class="loading-message">Initializing...</p>
      </div>
    </div>
    
    <!-- Status bar -->
    <StatusBar v-if="appStore.startupState !== 'uninitialized' && showContent" />
  </div>
</template>

<style scoped>
.app-layout {
  display: flex;
  flex-direction: column;
  height: 100vh;
  width: 100vw;
  background-color: var(--color-bg-primary);
  overflow: hidden;
}

.main-content {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.initial-loading {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--gradient-glow), var(--color-bg-primary);
}

.loading-logo {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1.5rem;
}

.logo-icon {
  width: 80px;
  height: 80px;
  border-radius: 20px;
  padding: 12px;
  background: var(--color-bg-secondary);
  border: 1px solid var(--color-border);
}

.logo-icon svg {
  width: 100%;
  height: 100%;
}

.loading-logo h1 {
  font-size: 2rem;
  font-weight: 700;
  letter-spacing: 0.1em;
}

.loading-message {
  color: var(--color-text-secondary);
  font-size: 0.875rem;
}
</style>
