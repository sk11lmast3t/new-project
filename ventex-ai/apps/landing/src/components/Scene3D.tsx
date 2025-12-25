'use client'

import { Canvas, useFrame } from '@react-three/fiber'
import { useRef, Suspense } from 'react'
import { Float, MeshDistortMaterial } from '@react-three/drei'
import * as THREE from 'three'

function AnimatedSphere() {
    const meshRef = useRef<THREE.Mesh>(null)

    useFrame((state) => {
        if (meshRef.current) {
            meshRef.current.rotation.x = state.clock.getElapsedTime() * 0.1
            meshRef.current.rotation.y = state.clock.getElapsedTime() * 0.15
        }
    })

    return (
        <Float speed={2} rotationIntensity={0.5} floatIntensity={1}>
            <mesh ref={meshRef} scale={2}>
                <icosahedronGeometry args={[1, 4]} />
                <MeshDistortMaterial
                    color="#6366f1"
                    attach="material"
                    distort={0.3}
                    speed={2}
                    roughness={0.4}
                    metalness={0.8}
                />
            </mesh>
        </Float>
    )
}

function AnimatedTorus() {
    const meshRef = useRef<THREE.Mesh>(null)

    useFrame((state) => {
        if (meshRef.current) {
            meshRef.current.rotation.x = state.clock.getElapsedTime() * 0.2
            meshRef.current.rotation.z = state.clock.getElapsedTime() * 0.1
        }
    })

    return (
        <Float speed={1.5} rotationIntensity={0.3} floatIntensity={0.5}>
            <mesh ref={meshRef} position={[4, 0, -2]} scale={1.5}>
                <torusGeometry args={[1, 0.3, 16, 100]} />
                <meshStandardMaterial
                    color="#8b5cf6"
                    roughness={0.3}
                    metalness={0.9}
                    wireframe
                />
            </mesh>
        </Float>
    )
}

function AnimatedBox() {
    const meshRef = useRef<THREE.Mesh>(null)

    useFrame((state) => {
        if (meshRef.current) {
            meshRef.current.rotation.y = state.clock.getElapsedTime() * 0.3
            meshRef.current.rotation.z = state.clock.getElapsedTime() * 0.2
        }
    })

    return (
        <Float speed={1} rotationIntensity={0.4} floatIntensity={0.8}>
            <mesh ref={meshRef} position={[-4, 1, -1]} scale={1}>
                <boxGeometry args={[1, 1, 1]} />
                <meshStandardMaterial
                    color="#d946ef"
                    roughness={0.2}
                    metalness={0.8}
                />
            </mesh>
        </Float>
    )
}

function Particles() {
    const pointsRef = useRef<THREE.Points>(null)
    const count = 500

    const positions = new Float32Array(count * 3)
    for (let i = 0; i < count; i++) {
        positions[i * 3] = (Math.random() - 0.5) * 20
        positions[i * 3 + 1] = (Math.random() - 0.5) * 20
        positions[i * 3 + 2] = (Math.random() - 0.5) * 20
    }

    useFrame((state) => {
        if (pointsRef.current) {
            pointsRef.current.rotation.y = state.clock.getElapsedTime() * 0.02
        }
    })

    return (
        <points ref={pointsRef}>
            <bufferGeometry>
                <bufferAttribute
                    attach="attributes-position"
                    args={[positions, 3]}
                />
            </bufferGeometry>
            <pointsMaterial
                size={0.02}
                color="#6366f1"
                transparent
                opacity={0.6}
                sizeAttenuation
            />
        </points>
    )
}

export default function Scene3D() {
    return (
        <Canvas
            camera={{ position: [0, 0, 8], fov: 45 }}
            dpr={[1, 2]}
            gl={{ antialias: true, alpha: true }}
        >
            <Suspense fallback={null}>
                <ambientLight intensity={0.2} />
                <directionalLight position={[10, 10, 5]} intensity={1} />
                <pointLight position={[-10, -10, -5]} intensity={0.5} color="#8b5cf6" />

                <AnimatedSphere />
                <AnimatedTorus />
                <AnimatedBox />
                <Particles />
            </Suspense>
        </Canvas>
    )
}
