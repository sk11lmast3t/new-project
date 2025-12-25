import './globals.css'
import type { Metadata } from 'next'
import { Inter } from 'next/font/google'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
    title: 'VENTEX AI — Infinite 3D scenes. Zero cloud. Your GPU only.',
    description: 'The first 100% offline, GPU-accelerated Text + Image to 3D Scene Composer. Create stunning 3D objects with AI, completely offline.',
    keywords: '3D generation, AI, offline, GPU, text to 3D, image to 3D, TRELLIS, Tauri',
    authors: [{ name: 'VENTEX AI Team' }],
    openGraph: {
        title: 'VENTEX AI — Infinite 3D scenes. Zero cloud. Your GPU only.',
        description: 'The first 100% offline, GPU-accelerated Text + Image to 3D Scene Composer.',
        url: 'https://ventex.ai',
        siteName: 'VENTEX AI',
        type: 'website',
    },
    twitter: {
        card: 'summary_large_image',
        title: 'VENTEX AI — Infinite 3D scenes. Zero cloud. Your GPU only.',
        description: 'The first 100% offline, GPU-accelerated Text + Image to 3D Scene Composer.',
    },
}

export default function RootLayout({
    children,
}: {
    children: React.ReactNode
}) {
    return (
        <html lang="en" className="dark">
            <body className={inter.className}>{children}</body>
        </html>
    )
}
