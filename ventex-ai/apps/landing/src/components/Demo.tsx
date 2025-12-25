'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { Upload, Sparkles, ArrowRight } from 'lucide-react'

export default function Demo() {
    const [prompt, setPrompt] = useState('')
    const [isGenerating, setIsGenerating] = useState(false)

    const handleGenerate = () => {
        if (!prompt.trim()) return
        setIsGenerating(true)
        // Simulate generation
        setTimeout(() => setIsGenerating(false), 3000)
    }

    return (
        <section id="demo" className="py-32 relative">
            <div className="absolute inset-0 bg-gradient-to-b from-transparent via-indigo-500/5 to-transparent" />

            <div className="max-w-7xl mx-auto px-6 relative">
                {/* Header */}
                <div className="text-center mb-16">
                    <motion.span
                        initial={{ opacity: 0 }}
                        whileInView={{ opacity: 1 }}
                        viewport={{ once: true }}
                        className="text-indigo-400 font-semibold mb-4 block"
                    >
                        LIVE DEMO
                    </motion.span>
                    <motion.h2
                        initial={{ opacity: 0, y: 20 }}
                        whileInView={{ opacity: 1, y: 0 }}
                        viewport={{ once: true }}
                        className="text-4xl md:text-5xl font-bold mb-6"
                    >
                        Try it <span className="gradient-text">right now</span>
                    </motion.h2>
                    <motion.p
                        initial={{ opacity: 0, y: 20 }}
                        whileInView={{ opacity: 1, y: 0 }}
                        viewport={{ once: true }}
                        transition={{ delay: 0.1 }}
                        className="text-xl text-gray-400 max-w-2xl mx-auto"
                    >
                        This is a web preview. The desktop app with full AI runs on your GPU.
                    </motion.p>
                </div>

                {/* Demo interface */}
                <motion.div
                    initial={{ opacity: 0, y: 40 }}
                    whileInView={{ opacity: 1, y: 0 }}
                    viewport={{ once: true }}
                    className="max-w-4xl mx-auto"
                >
                    <div className="rounded-3xl glass overflow-hidden">
                        {/* 3D Preview area */}
                        <div className="aspect-video bg-bg-secondary relative">
                            <div className="absolute inset-0 bg-gradient-to-br from-indigo-500/10 to-purple-500/10" />

                            {/* Grid */}
                            <div className="absolute inset-0 grid grid-cols-8 grid-rows-6 gap-px opacity-20">
                                {Array(48).fill(0).map((_, i) => (
                                    <div key={i} className="border border-white/10" />
                                ))}
                            </div>

                            {/* Demo object */}
                            <div className="absolute inset-0 flex items-center justify-center">
                                {isGenerating ? (
                                    <div className="text-center">
                                        <div className="w-16 h-16 mx-auto mb-4 rounded-full border-2 border-indigo-500 border-t-transparent animate-spin" />
                                        <p className="text-gray-400">Generating your 3D object...</p>
                                    </div>
                                ) : (
                                    <div className="w-32 h-32 animate-float">
                                        <svg viewBox="0 0 100 100" className="w-full h-full">
                                            <defs>
                                                <linearGradient id="demoGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                                                    <stop offset="0%" stopColor="#6366f1" />
                                                    <stop offset="50%" stopColor="#8b5cf6" />
                                                    <stop offset="100%" stopColor="#d946ef" />
                                                </linearGradient>
                                            </defs>
                                            <polygon
                                                points="50,10 90,30 90,70 50,90 10,70 10,30"
                                                fill="none"
                                                stroke="url(#demoGrad)"
                                                strokeWidth="2"
                                                className="animate-spin-slow"
                                                style={{ transformOrigin: '50px 50px' }}
                                            />
                                            <line x1="50" y1="10" x2="50" y2="90" stroke="url(#demoGrad)" strokeWidth="1.5" />
                                            <line x1="10" y1="30" x2="90" y2="70" stroke="url(#demoGrad)" strokeWidth="1" opacity="0.5" />
                                            <line x1="90" y1="30" x2="10" y2="70" stroke="url(#demoGrad)" strokeWidth="1" opacity="0.5" />
                                        </svg>
                                    </div>
                                )}
                            </div>

                            {/* Upload zone */}
                            <div className="absolute top-4 right-4">
                                <button className="flex items-center gap-2 px-4 py-2 rounded-lg glass hover:bg-white/10 transition-colors">
                                    <Upload size={16} />
                                    <span className="text-sm">Drop Image</span>
                                </button>
                            </div>
                        </div>

                        {/* Prompt input */}
                        <div className="p-6 border-t border-white/5">
                            <div className="flex items-center gap-4">
                                <div className="flex-1 relative">
                                    <Sparkles className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-indigo-400" />
                                    <input
                                        type="text"
                                        value={prompt}
                                        onChange={(e) => setPrompt(e.target.value)}
                                        placeholder="Describe your 3D object... e.g., 'A futuristic gaming chair with RGB lights'"
                                        className="w-full pl-12 pr-4 py-4 bg-white/5 border border-white/10 rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-indigo-500 transition-colors"
                                        onKeyDown={(e) => e.key === 'Enter' && handleGenerate()}
                                    />
                                </div>
                                <button
                                    onClick={handleGenerate}
                                    disabled={!prompt.trim() || isGenerating}
                                    className="flex items-center gap-2 px-6 py-4 bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500 rounded-xl font-semibold disabled:opacity-50 disabled:cursor-not-allowed hover:opacity-90 transition-opacity"
                                >
                                    {isGenerating ? (
                                        <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                                    ) : (
                                        <>
                                            Generate
                                            <ArrowRight size={18} />
                                        </>
                                    )}
                                </button>
                            </div>
                            <p className="mt-3 text-sm text-gray-500 text-center">
                                💡 This is a UI demo. Download the app for real AI-powered 3D generation.
                            </p>
                        </div>
                    </div>
                </motion.div>
            </div>
        </section>
    )
}
