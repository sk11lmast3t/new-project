'use client'

import { motion } from 'framer-motion'
import {
    Cpu,
    Lock,
    Zap,
    Layers,
    Download,
    Palette,
    Box,
    Shield
} from 'lucide-react'

const features = [
    {
        icon: Cpu,
        title: 'GPU-Accelerated',
        description: 'Harness your RTX, AMD, or Apple Silicon GPU for blazing fast 3D generation. No cloud required.',
    },
    {
        icon: Lock,
        title: '100% Offline',
        description: 'After initial model download, works completely offline. Your data never leaves your machine.',
    },
    {
        icon: Zap,
        title: 'Instant Results',
        description: 'Generate detailed 3D objects in ~5 seconds. Perfect for rapid prototyping and iteration.',
    },
    {
        icon: Palette,
        title: 'Style Transfer',
        description: 'Upload reference images for perfect color, lighting, and style matching using OpenCLIP.',
    },
    {
        icon: Layers,
        title: 'Scene Composer',
        description: 'Arrange multiple objects in a real-time WebGPU viewport. Export entire scenes to Blender.',
    },
    {
        icon: Box,
        title: 'Multiple Formats',
        description: 'Export to GLB, GLTF, OBJ, FBX. One-click integration with Blender, Unity, and Unreal.',
    },
    {
        icon: Download,
        title: 'Auto-Updates',
        description: 'Silent delta updates keep you on the latest version without interrupting your workflow.',
    },
    {
        icon: Shield,
        title: 'Secure & Private',
        description: 'All models encrypted with AES-256. Zero telemetry by default. Your creations are yours.',
    },
]

export default function Features() {
    return (
        <section id="features" className="py-32 relative">
            <div className="max-w-7xl mx-auto px-6">
                {/* Header */}
                <div className="text-center mb-20">
                    <motion.span
                        initial={{ opacity: 0 }}
                        whileInView={{ opacity: 1 }}
                        viewport={{ once: true }}
                        className="text-indigo-400 font-semibold mb-4 block"
                    >
                        FEATURES
                    </motion.span>
                    <motion.h2
                        initial={{ opacity: 0, y: 20 }}
                        whileInView={{ opacity: 1, y: 0 }}
                        viewport={{ once: true }}
                        className="text-4xl md:text-5xl font-bold mb-6"
                    >
                        Everything you need.
                        <br />
                        <span className="gradient-text">Nothing you don't.</span>
                    </motion.h2>
                    <motion.p
                        initial={{ opacity: 0, y: 20 }}
                        whileInView={{ opacity: 1, y: 0 }}
                        viewport={{ once: true }}
                        transition={{ delay: 0.1 }}
                        className="text-xl text-gray-400 max-w-2xl mx-auto"
                    >
                        Built from the ground up for creators who demand privacy, speed, and professional-quality output.
                    </motion.p>
                </div>

                {/* Feature grid */}
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                    {features.map((feature, index) => (
                        <motion.div
                            key={feature.title}
                            initial={{ opacity: 0, y: 20 }}
                            whileInView={{ opacity: 1, y: 0 }}
                            viewport={{ once: true }}
                            transition={{ delay: index * 0.1 }}
                            className="group p-6 rounded-2xl glass hover:bg-white/5 transition-all duration-300"
                        >
                            <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-indigo-500/20 to-purple-500/20 flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
                                <feature.icon className="w-6 h-6 text-indigo-400" />
                            </div>
                            <h3 className="text-lg font-semibold mb-2">{feature.title}</h3>
                            <p className="text-gray-400 text-sm leading-relaxed">{feature.description}</p>
                        </motion.div>
                    ))}
                </div>
            </div>
        </section>
    )
}
