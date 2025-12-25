import './globals.css'
import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import { ClerkProvider } from '@clerk/nextjs'
import { dark } from '@clerk/themes'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
    title: 'VENTEX AI Admin',
    description: 'Admin panel for VENTEX AI',
}

export default function RootLayout({
    children,
}: {
    children: React.ReactNode
}) {
    return (
        <ClerkProvider
            appearance={{
                baseTheme: dark,
                variables: {
                    colorPrimary: '#6366f1',
                    colorBackground: '#0a0a0f',
                    colorText: '#ffffff',
                },
            }}
        >
            <html lang="en" className="dark">
                <body className={inter.className}>{children}</body>
            </html>
        </ClerkProvider>
    )
}
