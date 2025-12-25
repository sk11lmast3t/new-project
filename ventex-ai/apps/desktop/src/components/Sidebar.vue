<script setup lang="ts">
import { ref } from 'vue'
import { useAppStore } from '../stores/app'
import { open } from '@tauri-apps/plugin-dialog'
import { 
  FolderOpen, 
  FilePlus, 
  Layers, 
  Settings, 
  Sun,
  Moon,
  LayoutDashboard as LayoutIcon
} from 'lucide-vue-next'
import { useThemeStore } from '../stores/theme'

const appStore = useAppStore()
const themeStore = useThemeStore()

const showNewProjectDialog = ref(false)
const newProjectName = ref('')

async function handleNewProject() {
  if (newProjectName.value.trim()) {
    await appStore.newProject(newProjectName.value)
    showNewProjectDialog.value = false
    newProjectName.value = ''
  }
}

async function handleOpenProject() {
  const selected = await open({
    multiple: false,
    filters: [{ name: 'VENTEX Project', extensions: ['ventex'] }],
  })
  
  if (selected) {
    await appStore.openProject(selected)
  }
}

function handleResetLayout() {
  window.dispatchEvent(new CustomEvent('reset-layout'))
}
</script>

<template>
  <aside class="sidebar">
    <!-- Header -->
    <div class="sidebar-header">
      <div class="logo">
        <svg viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M16 2L30 9V23L16 30L2 23V9L16 2Z" stroke="url(#sidebarGradient)" stroke-width="1.5" fill="none"/>
          <path d="M16 2L16 30" stroke="url(#sidebarGradient)" stroke-width="1.5"/>
          <defs>
            <linearGradient id="sidebarGradient" x1="2" y1="2" x2="30" y2="30">
              <stop offset="0%" stop-color="#6366f1"/>
              <stop offset="100%" stop-color="#d946ef"/>
            </linearGradient>
          </defs>
        </svg>
        <span class="logo-text">VENTEX</span>
      </div>
      <button class="theme-toggle" @click="themeStore.toggleTheme()" :title="themeStore.theme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'">
        <Sun v-if="themeStore.theme === 'dark'" :size="18" />
        <Moon v-else :size="18" />
      </button>
    </div>

    <!-- Project Actions -->
    <div class="sidebar-section">
      <div class="section-title">Project</div>
      <div class="action-buttons">
        <button class="action-btn" @click="showNewProjectDialog = true" title="New Project">
          <FilePlus :size="18" />
        </button>
        <button class="action-btn" @click="handleOpenProject" title="Open Project">
          <FolderOpen :size="18" />
        </button>
        <button class="action-btn" @click="appStore.saveProject" title="Save">
          <Layers :size="18" />
        </button>
        <button class="action-btn" @click="handleResetLayout" title="Reset Layout">
          <LayoutIcon :size="18" />
        </button>
        <router-link to="/settings" class="action-btn" title="Settings">
          <Settings :size="18" />
        </router-link>
      </div>
      <div v-if="appStore.currentProjectName" class="current-project">
        {{ appStore.currentProjectName }}
      </div>
    </div>

    <!-- Spacer to push content up (since we removed the lists) -->
    <div class="flex-1"></div>

    <!-- New Project Dialog -->
    <Teleport to="body">
      <div v-if="showNewProjectDialog" class="dialog-overlay" @click="showNewProjectDialog = false">
        <div class="dialog" @click.stop>
          <h3>New Project</h3>
          <input 
            v-model="newProjectName" 
            type="text" 
            placeholder="Project Name"
            class="dialog-input"
            @keyup.enter="handleNewProject"
            autofocus
          />
          <div class="dialog-actions">
            <button class="btn-secondary" @click="showNewProjectDialog = false">Cancel</button>
            <button class="btn-primary" @click="handleNewProject">Create</button>
          </div>
        </div>
      </div>
    </Teleport>
  </aside>
</template>

<style scoped>
.sidebar {
  width: 280px;
  height: 100%;
  background: var(--color-bg-secondary);
  border-right: 1px solid var(--color-border);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.sidebar-header {
  padding: 1rem;
  border-bottom: 1px solid var(--color-border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}

.logo {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.logo svg {
  width: 28px;
  height: 28px;
}

.theme-toggle {
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: 6px;
  padding: 0.5rem;
  cursor: pointer;
  color: var(--color-text-secondary);
  transition: all 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.theme-toggle:hover {
  background: var(--color-bg-hover);
  color: var(--color-text-primary);
  border-color: var(--color-border-active);
}

.logo-text {
  font-weight: 700;
  font-size: 1rem;
  letter-spacing: 0.1em;
  background: var(--gradient-primary);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.sidebar-section {
  padding: 1rem;
  border-bottom: 1px solid var(--color-border);
}

.sidebar-section.flex-1 {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border-bottom: none;
}

.section-title {
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-text-secondary);
  margin-bottom: 0.75rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.action-buttons {
  display: flex;
  gap: 0.5rem;
}

.action-btn {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all 0.2s ease;
}

.action-btn:hover {
  background: var(--color-bg-hover);
  color: var(--color-text-primary);
  border-color: var(--color-border-active);
}

.current-project {
  margin-top: 0.75rem;
  padding: 0.5rem 0.75rem;
  background: var(--color-bg-tertiary);
  border-radius: 6px;
  font-size: 0.875rem;
  color: var(--color-text-primary);
}

.add-btn {
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-accent);
  border: none;
  border-radius: 4px;
  color: white;
  cursor: pointer;
  transition: background 0.2s;
}

.add-btn:hover {
  background: var(--color-accent-hover);
}



/* Dialog */
.dialog-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.dialog {
  background: var(--color-bg-secondary);
  border: 1px solid var(--color-border);
  border-radius: 12px;
  padding: 1.5rem;
  min-width: 320px;
}

.dialog h3 {
  font-size: 1.125rem;
  font-weight: 600;
  margin-bottom: 1rem;
}

.dialog-input {
  width: 100%;
  padding: 0.75rem 1rem;
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  color: var(--color-text-primary);
  font-size: 0.875rem;
  margin-bottom: 1rem;
}

.dialog-input:focus {
  outline: none;
  border-color: var(--color-accent);
}

.dialog-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
}

.btn-secondary {
  padding: 0.5rem 1rem;
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: 6px;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all 0.2s;
}

.btn-secondary:hover {
  background: var(--color-bg-hover);
  color: var(--color-text-primary);
}

.btn-primary {
  padding: 0.5rem 1rem;
  background: var(--color-accent);
  border: none;
  border-radius: 6px;
  color: white;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-primary:hover {
  background: var(--color-accent-hover);
}
</style>
