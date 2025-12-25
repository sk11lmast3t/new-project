'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { Check, X } from 'lucide-react'

const plans = [
    {
        name: 'Trial',
        price: { monthly: 0, yearly: 0 },
        description: '14 days of full access',
        features: [
            { name: 'Unlimited generations', included: true },
            { name: 'All AI models', included: true },
            { name: 'WebGPU viewport', included: true },
            { name: '1K textures', included: true },
            { name: '4K textures', included: false },
            { name: 'Commercial license', included: false },
            { name: 'Batch processing', included: false },
            { name: 'Priority support', included: false },
        ],
        cta: 'Start Free Trial',
        popular: false,
    },
    {
        name: 'Indie',
        price: { monthly: 12, yearly: 99 },
        description: 'Perfect for hobbyists',
        features: [
            { name: 'Unlimited generations', included: true },
            { name: 'All AI models', included: true },
            { name: 'WebGPU viewport', included: true },
            { name: '1K textures', included: true },
            { name: '4K textures', included: false },
            { name: 'Personal use license', included: true },
            { name: 'Batch processing', included: false },
            { name: 'Email support', included: true },
        ],
        cta: 'Get Indie',
        popular: false,
    },
    {
        name: 'Pro',
        price: { monthly: 29, yearly: 249 },
        description: 'For professionals',
        features: [
            { name: 'Unlimited generations', included: true },
            { name: 'All AI models', included: true },
            { name: 'WebGPU viewport', included: true },
            { name: '1K textures', included: true },
            { name: '4K textures', included: true },
            { name: 'Commercial license', included: true },
            { name: 'Batch processing (10x)', included: true },
            { name: 'Priority support', included: true },
        ],
        cta: 'Get Pro',
        popular: true,
    },
    {
        name: 'Studio',
        price: { monthly: null, yearly: 499 },
        description: '5 seats for teams',
        features: [
            { name: 'Everything in Pro', included: true },
            { name: '5 team seats', included: true },
            { name: 'Batch processing (50x)', included: true },
            { name: 'Shared asset library', included: true },
            { name: 'SSO integration', included: true },
            { name: 'Dedicated support', included: true },
            { name: 'Custom training', included: true },
            { name: 'SLA guarantee', included: true },
        ],
        cta: 'Contact Sales',
        popular: false,
    },
]

export default function Pricing() {
    const [isYearly, setIsYearly] = useState(true)

    return (
        <section id="pricing" className="py-32 relative">
            <div className="max-w-7xl mx-auto px-6">
                {/* Header */}
                <div className="text-center mb-16">
                    <motion.span
                        initial={{ opacity: 0 }}
                        whileInView={{ opacity: 1 }}
                        viewport={{ once: true }}
                        className="text-indigo-400 font-semibold mb-4 block"
                    >
                        PRICING
                    </motion.span>
                    <motion.h2
                        initial={{ opacity: 0, y: 20 }}
                        whileInView={{ opacity: 1, y: 0 }}
                        viewport={{ once: true }}
                        className="text-4xl md:text-5xl font-bold mb-6"
                    >
                        Simple, <span className="gradient-text">transparent</span> pricing
                    </motion.h2>
                    <motion.p
                        initial={{ opacity: 0, y: 20 }}
                        whileInView={{ opacity: 1, y: 0 }}
                        viewport={{ once: true }}
                        transition={{ delay: 0.1 }}
                        className="text-xl text-gray-400 max-w-2xl mx-auto mb-10"
                    >
                        One-time activation. No recurring cloud fees. Your GPU, your rules.
                    </motion.p>

                    {/* Toggle */}
                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        whileInView={{ opacity: 1, y: 0 }}
                        viewport={{ once: true }}
                        transition={{ delay: 0.2 }}
                        className="inline-flex items-center gap-4 p-1.5 rounded-full glass"
                    >
                        <button
                            onClick={() => setIsYearly(false)}
                            className={`px-6 py-2 rounded-full text-sm font-medium transition-all ${!isYearly ? 'bg-white text-black' : 'text-gray-400 hover:text-white'
                                }`}
                        >
                            Monthly
                        </button>
                        <button
                            onClick={() => setIsYearly(true)}
                            className={`px-6 py-2 rounded-full text-sm font-medium transition-all ${isYearly ? 'bg-white text-black' : 'text-gray-400 hover:text-white'
                                }`}
                        >
                            Yearly
                            <span className="ml-2 text-xs text-green-400">Save 30%</span>
                        </button>
                    </motion.div>
                </div>

                {/* Plans grid */}
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                    {plans.map((plan, index) => (
                        <motion.div
                            key={plan.name}
                            initial={{ opacity: 0, y: 20 }}
                            whileInView={{ opacity: 1, y: 0 }}
                            viewport={{ once: true }}
                            transition={{ delay: index * 0.1 }}
                            className={`relative rounded-2xl p-6 ${plan.popular
                                    ? 'bg-gradient-to-b from-indigo-500/20 to-purple-500/10 border-2 border-indigo-500/50'
                                    : 'glass'
                                }`}
                        >
                            {plan.popular && (
                                <div className="absolute -top-3 left-1/2 -translate-x-1/2 px-4 py-1 bg-gradient-to-r from-indigo-500 to-purple-500 rounded-full text-xs font-semibold">
                                    MOST POPULAR
                                </div>
                            )}

                            <div className="text-center mb-6">
                                <h3 className="text-xl font-semibold mb-1">{plan.name}</h3>
                                <p className="text-sm text-gray-400 mb-4">{plan.description}</p>
                                <div className="flex items-baseline justify-center gap-1">
                                    {plan.price.monthly === 0 ? (
                                        <span className="text-4xl font-bold">Free</span>
                                    ) : plan.price.monthly === null ? (
                                        <>
                                            <span className="text-4xl font-bold">${plan.price.yearly}</span>
                                            <span className="text-gray-400">/year</span>
                                        </>
                                    ) : (
                                        <>
                                            <span className="text-4xl font-bold">
                                                ${isYearly ? plan.price.yearly : plan.price.monthly}
                                            </span>
                                            <span className="text-gray-400">
                                                /{isYearly ? 'year' : 'month'}
                                            </span>
                                        </>
                                    )}
                                </div>
                            </div>

                            <ul className="space-y-3 mb-6">
                                {plan.features.map((feature) => (
                                    <li key={feature.name} className="flex items-center gap-3 text-sm">
                                        {feature.included ? (
                                            <Check className="w-4 h-4 text-green-400 flex-shrink-0" />
                                        ) : (
                                            <X className="w-4 h-4 text-gray-600 flex-shrink-0" />
                                        )}
                                        <span className={feature.included ? 'text-gray-300' : 'text-gray-600'}>
                                            {feature.name}
                                        </span>
                                    </li>
                                ))}
                            </ul>

                            <button
                                className={`w-full py-3 rounded-xl font-semibold transition-all ${plan.popular
                                        ? 'bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500 hover:opacity-90'
                                        : 'bg-white/10 hover:bg-white/20'
                                    }`}
                            >
                                {plan.cta}
                            </button>
                        </motion.div>
                    ))}
                </div>

                {/* Money back guarantee */}
                <motion.p
                    initial={{ opacity: 0 }}
                    whileInView={{ opacity: 1 }}
                    viewport={{ once: true }}
                    className="text-center text-gray-500 mt-12"
                >
                    💳 Secure payment via Stripe • 30-day money-back guarantee • Cancel anytime
                </motion.p>
            </div>
        </section>
    )
}
