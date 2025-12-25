'use client'

import Hero from '@/components/Hero'
import Features from '@/components/Features'
import Demo from '@/components/Demo'
import Pricing from '@/components/Pricing'
import Footer from '@/components/Footer'
import Navbar from '@/components/Navbar'

export default function Home() {
    return (
        <main className="noise">
            <Navbar />
            <Hero />
            <Features />
            <Demo />
            <Pricing />
            <Footer />
        </main>
    )
}
