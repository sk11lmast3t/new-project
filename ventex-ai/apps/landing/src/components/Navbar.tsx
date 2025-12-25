'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { Menu, X } from 'lucide-react'

export default function Navbar() {
    const [isScrolled, setIsScrolled] = useState(false)
    const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false)

    useEffect(() => {
        const handleScroll = () => {
            setIsScrolled(window.scrollY > 50)
        }
        window.addEventListener('scroll', handleScroll)
        return () => window.removeEventListener('scroll', handleScroll)
    }, [])

    return (
        <nav className={`fixed top-0 left-0 right-0 z-50 transition-all duration-300 ${isScrolled ? 'bg-bg-primary/80 backdrop-blur-xl border-b border-white/5' : ''
            }`}>
            <div className="max-w-7xl mx-auto px-6 py-4">
                <div className="flex items-center justify-between">
                    {/* Logo */}
                    <Link href="/" className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center">
                            <svg viewBox="0 0 24 24" className="w-6 h-6 text-white" fill="none" stroke="currentColor" strokeWidth="1.5">
                                <path d="M12 2L22 7V17L12 22L2 17V7L12 2Z" />
                                <path d="M12 2L12 22" />
                            </svg>
                        </div>
                        <span className="text-xl font-bold gradient-text">VENTEX AI</span>
                    </Link>

                    {/* Desktop Nav */}
                    <div className="hidden md:flex items-center gap-8">
                        <a href="#features" className="text-gray-400 hover:text-white transition-colors">Features</a>
                        <a href="#demo" className="text-gray-400 hover:text-white transition-colors">Demo</a>
                        <a href="#pricing" className="text-gray-400 hover:text-white transition-colors">Pricing</a>
                        <a href="https://docs.ventex.ai" className="text-gray-400 hover:text-white transition-colors">Docs</a>
                    </div>

                    {/* CTA */}
                    <div className="hidden md:flex items-center gap-4">
                        <a
                            href="#download"
                            className="px-5 py-2.5 bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500 rounded-lg font-semibold hover:opacity-90 transition-opacity"
                        >
                            Download Free
                        </a>
                    </div>

                    {/* Mobile menu button */}
                    <button
                        className="md:hidden text-gray-400"
                        onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
                    >
                        {isMobileMenuOpen ? <X size={24} /> : <Menu size={24} />}
                    </button>
                </div>

                {/* Mobile menu */}
                {isMobileMenuOpen && (
                    <div className="md:hidden mt-4 py-4 border-t border-white/10">
                        <div className="flex flex-col gap-4">
                            <a href="#features" className="text-gray-400 hover:text-white transition-colors">Features</a>
                            <a href="#demo" className="text-gray-400 hover:text-white transition-colors">Demo</a>
                            <a href="#pricing" className="text-gray-400 hover:text-white transition-colors">Pricing</a>
                            <a href="https://docs.ventex.ai" className="text-gray-400 hover:text-white transition-colors">Docs</a>
                            <a
                                href="#download"
                                className="mt-2 px-5 py-2.5 bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500 rounded-lg font-semibold text-center"
                            >
                                Download Free
                            </a>
                        </div>
                    </div>
                )}
            </div>
        </nav>
    )
}
