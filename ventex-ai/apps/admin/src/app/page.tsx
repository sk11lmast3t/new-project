import { auth, currentUser } from '@clerk/nextjs/server'
import { redirect } from 'next/navigation'
import Dashboard from '@/components/Dashboard'

export default async function HomePage() {
    const { userId } = await auth()

    if (!userId) {
        redirect('/sign-in')
    }

    const user = await currentUser()

    return (
        <Dashboard
            userName={user?.firstName || 'Admin'}
            userEmail={user?.emailAddresses[0]?.emailAddress || ''}
        />
    )
}
