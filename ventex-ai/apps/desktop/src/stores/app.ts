import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { invoke } from '@tauri-apps/api/core'

interface SystemInfo {
    os: string
    arch: string
    gpu_name: string
    gpu_memory_mb: number
    system_memory_mb: number
    app_version: string
    core_version: string
}

interface LicenseStatus {
    is_valid: boolean
    plan: string
    days_remaining: number
    email: string
    needs_activation: boolean
    needs_renewal: boolean
}

interface ProjectAsset {
    id: string
    name: string
    prompt: string
    position: [number, number, number]
    rotation: [number, number, number, number]
    scale: [number, number, number]
    created_at: number
    modified_at: number
}

interface GenerationProgress {
    stage: string
    progress: number
    message: string
    is_complete: boolean
    is_error: boolean
}

type StartupState = 'uninitialized' | 'initializing' | 'backend_starting' | 'ready' | 'error'

export const useAppStore = defineStore('app', () => {
    // State
    const startupState = ref<StartupState>('uninitialized')
    const isInitialized = ref(false)
    const isLoading = ref(false)
    const initializationError = ref<string | null>(null)
    const systemInfo = ref<SystemInfo | null>(null)
    const licenseStatus = ref<LicenseStatus | null>(null)
    const currentProjectName = ref<string | null>(null)
    const assets = ref<ProjectAsset[]>([])
    const selectedAssetId = ref<string | null>(null)
    const generationProgress = ref<GenerationProgress | null>(null)
    // Layout state - will be managed by useLayout composable
    // Keeping these for backward compatibility
    const sidebarVisible = ref(true)
    const viewportVisible = ref(true)
    const promptText = ref('')
    const referenceImages = ref<string[]>([])

    // Generation Settings
    const generationQuality = ref(0.8)
    const generateTextures = ref(true)
    const textureResolution = ref(1024)

    // Viewport Teleport Target
    const viewportContainer = ref<HTMLElement | null>(null)

    // Computed
    const isLicensed = computed(() => licenseStatus.value?.is_valid ?? false)
    const licensePlan = computed(() => licenseStatus.value?.plan ?? 'None')
    const selectedAsset = computed(() => assets.value.find(a => a.id === selectedAssetId.value))
    const isGenerating = computed(() => generationProgress.value && !generationProgress.value.is_complete)
    const hasUnsavedChanges = computed(() => currentProjectName.value !== null)

    // Actions
    function initialize() {
        // Don't block - start initialization in background
        // This allows UI to render immediately
        if (startupState.value !== 'uninitialized') {
            return // Already initializing or initialized
        }

        startupState.value = 'initializing'
        isInitialized.value = true // Allow UI to render

        // Run initialization in background
        Promise.all([
            loadSystemInfo(),
            loadLicenseStatus(),
        ]).then(() => {
            startupState.value = 'ready'
            isLoading.value = false
        }).catch((error) => {
            console.error('Failed to initialize:', error)
            initializationError.value = String(error)
            startupState.value = 'error'
            isLoading.value = false
            // Still allow app to function with limited capabilities
        })
    }

    async function loadSystemInfo() {
        try {
            systemInfo.value = await invoke<SystemInfo>('get_system_info')
        } catch (error) {
            console.error('Failed to load system info:', error)
            // Continue without system info - app can still function
        }
    }

    async function loadLicenseStatus() {
        try {
            licenseStatus.value = await invoke<LicenseStatus>('get_license_status')
        } catch (error) {
            console.error('Failed to load license status:', error)
            // Continue without license info - show activation screen
            licenseStatus.value = {
                is_valid: false,
                plan: 'None',
                days_remaining: 0,
                email: '',
                needs_activation: true,
                needs_renewal: false,
            }
        }
    }

    async function activateLicense(key: string) {
        isLoading.value = true
        try {
            licenseStatus.value = await invoke<LicenseStatus>('activate_license', { licenseKey: key })
        } finally {
            isLoading.value = false
        }
    }

    async function startTrial() {
        isLoading.value = true
        try {
            licenseStatus.value = await invoke<LicenseStatus>('start_trial')
        } finally {
            isLoading.value = false
        }
    }

    async function newProject(name: string) {
        isLoading.value = true
        try {
            await invoke('new_project', { name })
            currentProjectName.value = name
            assets.value = []
            selectedAssetId.value = null
        } finally {
            isLoading.value = false
        }
    }

    async function openProject(path: string) {
        isLoading.value = true
        try {
            const metadata = await invoke<string>('open_project', { path })
            const parsed = JSON.parse(metadata)
            currentProjectName.value = parsed.name
            // Would load assets here
        } finally {
            isLoading.value = false
        }
    }

    async function saveProject() {
        if (!currentProjectName.value) return

        isLoading.value = true
        try {
            await invoke('save_project')
        } finally {
            isLoading.value = false
        }
    }

    async function saveProjectAs(path: string) {
        isLoading.value = true
        try {
            await invoke('save_project_as', { path })
        } finally {
            isLoading.value = false
        }
    }

    async function generate() {
        if (!promptText.value.trim()) return

        generationProgress.value = {
            stage: 'preparing',
            progress: 0,
            message: 'Starting generation...',
            is_complete: false,
            is_error: false,
        }

        try {
            const result = await invoke<{
                success: boolean
                asset_id: string | null
                generation_time_ms: number
                error: string | null
            }>('generate_3d', {
                request: {
                    prompt: promptText.value,
                    reference_images: referenceImages.value,
                    quality: generationQuality.value,
                    generate_textures: generateTextures.value,
                    texture_resolution: textureResolution.value,
                },
            })

            if (result.success && result.asset_id) {
                assets.value.push({
                    id: result.asset_id,
                    name: promptText.value.slice(0, 32),
                    prompt: promptText.value,
                    position: [0, 0, 0],
                    rotation: [0, 0, 0, 1],
                    scale: [1, 1, 1],
                    created_at: Date.now(),
                    modified_at: Date.now(),
                })
                selectedAssetId.value = result.asset_id
                promptText.value = ''
            }

            generationProgress.value = {
                stage: 'complete',
                progress: 1,
                message: result.success ? `Generated in ${result.generation_time_ms}ms` : result.error || 'Unknown error',
                is_complete: true,
                is_error: !result.success,
            }
        } catch (error) {
            generationProgress.value = {
                stage: 'error',
                progress: 0,
                message: String(error),
                is_complete: true,
                is_error: true,
            }
        }
    }

    async function cancelGeneration() {
        await invoke('cancel_generation')
        generationProgress.value = null
    }

    async function exportToBlender(outputDir: string) {
        isLoading.value = true
        try {
            const paths = await invoke<string[]>('export_to_blender', { outputDir })
            return paths
        } finally {
            isLoading.value = false
        }
    }

    function toggleSidebar() {
        sidebarVisible.value = !sidebarVisible.value
    }

    function toggleViewport() {
        viewportVisible.value = !viewportVisible.value
    }

    function selectAsset(id: string | null) {
        selectedAssetId.value = id
    }

    function deleteAsset(id: string) {
        assets.value = assets.value.filter(a => a.id !== id)
        if (selectedAssetId.value === id) {
            selectedAssetId.value = null
        }
    }

    function addReferenceImage(path: string) {
        if (!referenceImages.value.includes(path)) {
            referenceImages.value.push(path)
        }
    }

    function removeReferenceImage(path: string) {
        referenceImages.value = referenceImages.value.filter(p => p !== path)
    }

    function clearReferenceImages() {
        referenceImages.value = []
    }

    async function autoSave() {
        if (currentProjectName.value && hasUnsavedChanges.value) {
            await saveProject()
        }
    }

    function setViewportContainer(element: HTMLElement | null) {
        viewportContainer.value = element
    }

    return {
        // State
        startupState,
        isInitialized,
        isLoading,
        initializationError,
        systemInfo,
        licenseStatus,
        currentProjectName,
        assets,
        selectedAssetId,
        generationProgress,
        sidebarVisible,
        viewportVisible,
        promptText,
        referenceImages,
        // Generation Settings
        generationQuality,
        generateTextures,
        textureResolution,
        // Layout State
        viewportContainer,

        // Computed
        isLicensed,
        licensePlan,
        selectedAsset,
        isGenerating,
        hasUnsavedChanges,
        // Actions
        initialize,
        activateLicense,
        startTrial,
        newProject,
        openProject,
        saveProject,
        saveProjectAs,
        generate,
        cancelGeneration,
        exportToBlender,
        toggleSidebar,
        toggleViewport,
        selectAsset,
        deleteAsset,
        addReferenceImage,
        removeReferenceImage,
        clearReferenceImages,
        autoSave,
        setViewportContainer,
    }
})
