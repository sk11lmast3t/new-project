<script setup lang="ts">
</script>

<template>
  <div class="loading-overlay">
    <div class="loader">
      <div class="loader-ring"></div>
      <div class="loader-ring"></div>
      <div class="loader-ring"></div>
    </div>
  </div>
</template>

<style scoped>
.loading-overlay {
  position: fixed;
  inset: 0;
  background: rgba(10, 10, 15, 0.8);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
}

.loader {
  position: relative;
  width: 60px;
  height: 60px;
}

.loader-ring {
  position: absolute;
  inset: 0;
  border: 2px solid transparent;
  border-radius: 50%;
}

.loader-ring:nth-child(1) {
  border-top-color: #6366f1;
  animation: spin 1s linear infinite;
}

.loader-ring:nth-child(2) {
  inset: 8px;
  border-right-color: #8b5cf6;
  animation: spin 0.8s linear infinite reverse;
}

.loader-ring:nth-child(3) {
  inset: 16px;
  border-bottom-color: #d946ef;
  animation: spin 0.6s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
