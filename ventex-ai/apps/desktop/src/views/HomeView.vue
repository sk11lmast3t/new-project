<script setup lang="ts">
import { ref } from 'vue'
import DockLayout from '../layouts/DockLayout.vue'

const dockLayoutRef = ref<InstanceType<typeof DockLayout> | null>(null)

function handleResetLayout() {
  dockLayoutRef.value?.resetLayout()
}

// Expose for parent/sidebar usage if needed, though usually Sidebar is sibling
defineExpose({ handleResetLayout })
</script>

<template>
  <div class="home-view">
    <DockLayout ref="dockLayoutRef" />
  </div>
</template>

<style scoped>
.home-view {
  flex: 1;
  width: 100%;
  height: 100%;
  overflow: hidden;
  background: var(--color-bg-primary);
}
</style>
