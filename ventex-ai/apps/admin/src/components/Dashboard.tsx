'use client'

import { UserButton } from '@clerk/nextjs'
import {
    LayoutDashboard,
    Users,
    CreditCard,
    Key,
    Settings,
    BarChart3,
    TrendingUp,
    Activity,
    DollarSign,
    Download
} from 'lucide-react'
import { useState } from 'react'

interface DashboardProps {
    userName: string
    userEmail: string
}

// Mock data
const stats = [
    { label: 'Total Users', value: '12,847', change: '+12%', icon: Users },
    { label: 'Active Licenses', value: '8,392', change: '+8%', icon: Key },
    { label: 'MRR', value: '$127,450', change: '+15%', icon: DollarSign },
    { label: 'Downloads', value: '45,291', change: '+23%', icon: Download },
]

const recentUsers = [
    { name: 'Sarah Chen', email: 'sarah@example.com', plan: 'Pro', date: '2 min ago' },
    { name: 'Mike Johnson', email: 'mike@example.com', plan: 'Indie', date: '15 min ago' },
    { name: 'Emma Wilson', email: 'emma@example.com', plan: 'Studio', date: '1 hour ago' },
    { name: 'Alex Rivera', email: 'alex@example.com', plan: 'Trial', date: '2 hours ago' },
    { name: 'Jordan Lee', email: 'jordan@example.com', plan: 'Pro', date: '3 hours ago' },
]

const sidebarItems = [
    { name: 'Dashboard', icon: LayoutDashboard, active: true },
    { name: 'Users', icon: Users, active: false },
    { name: 'Licenses', icon: Key, active: false },
    { name: 'Revenue', icon: CreditCard, active: false },
    { name: 'Analytics', icon: BarChart3, active: false },
    { name: 'Settings', icon: Settings, active: false },
]

export default function Dashboard({ userName, userEmail }: DashboardProps) {
    const [activeItem, setActiveItem] = useState('Dashboard')

    return (
        <div className="min-h-screen flex">
            {/* Sidebar */}
            <aside className="w-64 bg-bg-secondary border-r border-white/5 p-4 flex flex-col">
                {/* Logo */}
                <div className="flex items-center gap-3 mb-8 px-2">
                    <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center">
                        <svg viewBox="0 0 24 24" className="w-6 h-6 text-white" fill="none" stroke="currentColor" strokeWidth="1.5">
                            <path d="M12 2L22 7V17L12 22L2 17V7L12 2Z" />
                        </svg>
                    </div>
                    <div>
                        <span className="font-bold gradient-text">VENTEX</span>
                        <span className="block text-xs text-gray-500">Admin Panel</span>
                    </div>
                </div>

                {/* Nav items */}
                <nav className="flex-1 space-y-1">
                    {sidebarItems.map((item) => (
                        <button
                            key={item.name}
                            onClick={() => setActiveItem(item.name)}
                            className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors ${activeItem === item.name
                                    ? 'bg-indigo-500/20 text-indigo-400'
                                    : 'text-gray-400 hover:bg-white/5 hover:text-white'
                                }`}
                        >
                            <item.icon size={18} />
                            {item.name}
                        </button>
                    ))}
                </nav>

                {/* User */}
                <div className="pt-4 border-t border-white/5">
                    <div className="flex items-center gap-3 px-2">
                        <UserButton afterSignOutUrl="/sign-in" />
                        <div className="flex-1 min-w-0">
                            <p className="text-sm font-medium truncate">{userName}</p>
                            <p className="text-xs text-gray-500 truncate">{userEmail}</p>
                        </div>
                    </div>
                </div>
            </aside>

            {/* Main content */}
            <main className="flex-1 p-8 overflow-auto">
                <div className="max-w-7xl mx-auto">
                    {/* Header */}
                    <div className="mb-8">
                        <h1 className="text-2xl font-bold">Dashboard</h1>
                        <p className="text-gray-400">Welcome back, {userName}</p>
                    </div>

                    {/* Stats grid */}
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
                        {stats.map((stat) => (
                            <div key={stat.label} className="p-6 rounded-xl glass">
                                <div className="flex items-center justify-between mb-4">
                                    <div className="w-10 h-10 rounded-lg bg-indigo-500/20 flex items-center justify-center">
                                        <stat.icon size={20} className="text-indigo-400" />
                                    </div>
                                    <span className="text-sm text-green-400 flex items-center gap-1">
                                        <TrendingUp size={14} />
                                        {stat.change}
                                    </span>
                                </div>
                                <p className="text-2xl font-bold mb-1">{stat.value}</p>
                                <p className="text-sm text-gray-400">{stat.label}</p>
                            </div>
                        ))}
                    </div>

                    {/* Charts placeholder */}
                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
                        <div className="p-6 rounded-xl glass">
                            <h3 className="font-semibold mb-4 flex items-center gap-2">
                                <BarChart3 size={18} className="text-indigo-400" />
                                Revenue Over Time
                            </h3>
                            <div className="h-64 flex items-center justify-center border border-dashed border-white/10 rounded-lg">
                                <p className="text-gray-500 text-sm">Chart placeholder (Recharts)</p>
                            </div>
                        </div>
                        <div className="p-6 rounded-xl glass">
                            <h3 className="font-semibold mb-4 flex items-center gap-2">
                                <Activity size={18} className="text-purple-400" />
                                User Activity
                            </h3>
                            <div className="h-64 flex items-center justify-center border border-dashed border-white/10 rounded-lg">
                                <p className="text-gray-500 text-sm">Chart placeholder (Recharts)</p>
                            </div>
                        </div>
                    </div>

                    {/* Recent users */}
                    <div className="p-6 rounded-xl glass">
                        <h3 className="font-semibold mb-4 flex items-center gap-2">
                            <Users size={18} className="text-indigo-400" />
                            Recent Users
                        </h3>
                        <div className="overflow-x-auto">
                            <table className="w-full">
                                <thead>
                                    <tr className="text-left text-sm text-gray-500 border-b border-white/5">
                                        <th className="pb-3 font-medium">Name</th>
                                        <th className="pb-3 font-medium">Email</th>
                                        <th className="pb-3 font-medium">Plan</th>
                                        <th className="pb-3 font-medium">Joined</th>
                                    </tr>
                                </thead>
                                <tbody className="text-sm">
                                    {recentUsers.map((user, i) => (
                                        <tr key={i} className="border-b border-white/5 last:border-0">
                                            <td className="py-3">{user.name}</td>
                                            <td className="py-3 text-gray-400">{user.email}</td>
                                            <td className="py-3">
                                                <span className={`px-2 py-1 rounded text-xs font-medium ${user.plan === 'Pro' ? 'bg-indigo-500/20 text-indigo-400' :
                                                        user.plan === 'Studio' ? 'bg-purple-500/20 text-purple-400' :
                                                            user.plan === 'Indie' ? 'bg-blue-500/20 text-blue-400' :
                                                                'bg-gray-500/20 text-gray-400'
                                                    }`}>
                                                    {user.plan}
                                                </span>
                                            </td>
                                            <td className="py-3 text-gray-400">{user.date}</td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </main>
        </div>
    )
}
