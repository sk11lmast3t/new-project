<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { TresCanvas } from '@tresjs/core'
import { OrbitControls, Grid } from '@tresjs/cientos'
import { useAppStore } from '../stores/app'

const appStore = useAppStore()

// Camera setup
const cameraPosition = ref([5, 5, 5] as [number, number, number])
const cameraTarget = ref([0, 0, 0] as [number, number, number])

// Watch for selected asset changes
watch(() => appStore.selectedAssetId, (id) => {
  if (id) {
    // Focus camera on selected object
    // In production, would animate camera to object position
  }
})

onMounted(() => {
  // Initialize scene
})
</script>

<template>
  <Teleport :to="appStore.viewportContainer" :disabled="!appStore.viewportContainer">
    <div class="viewport-3d">
      <TresCanvas 
        clear-color="#0a0a0f"
        :alpha="true"
        shadows
        window-size
      >
        <!-- Camera -->
        <TresPerspectiveCamera 
          :position="cameraPosition" 
          :look-at="cameraTarget"
          :fov="45"
          :near="0.1"
          :far="1000"
        />
        
        <!-- Controls -->
        <OrbitControls 
          :enableDamping="true"
          :dampingFactor="0.05"
          :rotateSpeed="0.5"
          :zoomSpeed="0.8"
        />

        <!-- Environment lighting -->
        <TresAmbientLight :intensity="0.3" />
        <TresDirectionalLight 
          :position="[10, 10, 5]" 
          :intensity="1" 
          :castShadow="true"
        />
        
        <!-- Grid -->
        <Grid 
          :args="[20, 20]"
          :cellSize="0.5"
          :cellThickness="0.5"
          :cellColor="'#2a2a38'"
          :sectionSize="5"
          :sectionThickness="1"
          :sectionColor="'#4a4a5a'"
          :fadeDistance="30"
          :fadeStrength="1"
          :followCamera="false"
          :infiniteGrid="true"
        />

        <!-- Demo objects when assets exist -->
        <template v-for="(asset, index) in appStore.assets" :key="asset.id">
          <TresMesh 
            :position="[index * 2, 0.5, 0]"
            :castShadow="true"
            :receiveShadow="true"
          >
            <TresBoxGeometry :args="[1, 1, 1]" />
            <TresMeshStandardMaterial 
              :color="asset.id === appStore.selectedAssetId ? '#6366f1' : '#8b5cf6'"
              :metalness="0.3"
              :roughness="0.7"
            />
          </TresMesh>
        </template>

        <!-- Center marker when no objects -->
        <TresMesh v-if="!appStore.assets.length" :position="[0, 0.25, 0]">
          <TresBoxGeometry :args="[0.5, 0.5, 0.5]" />
          <TresMeshStandardMaterial 
            color="#6366f1"
            :metalness="0.5"
            :roughness="0.5"
            :wireframe="true"
          />
        </TresMesh>
      </TresCanvas>
    </div>
  </Teleport>
</template>

<style scoped>
.viewport-3d {
  width: 100%;
  height: 100%;
  position: absolute;
  inset: 0;
}

.viewport-3d :deep(canvas) {
  display: block;
  width: 100%;
  height: 100%;
}
</style>
