"use client"

import { useEffect, useRef, useCallback } from "react"
import { motion } from "motion/react"

interface Node {
  x: number
  y: number
  vx: number
  vy: number
  radius: number
}

interface DataPacket {
  fromNode: number
  toNode: number
  progress: number
  speed: number
  isMousePacket?: boolean // New flag to distinguish mouse interaction packets
  startX?: number // For mouse packets starting position
  startY?: number // For mouse packets starting position
}

const PRIMARY_COLOR = "#FF3333"
const PRIMARY_COLOR_RGB = "255, 51, 51"

export function MeshNetworkCanvas() {
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const nodesRef = useRef<Node[]>([])
  const packetsRef = useRef<DataPacket[]>([])
  const mouseRef = useRef({ x: -1000, y: -1000, isActive: false })
  const animationRef = useRef<number>(0)
  const dimensionsRef = useRef({ width: 0, height: 0 })
  const resizeTimeoutRef = useRef<NodeJS.Timeout | null>(null)
  const initialAspectRef = useRef<number>(0)

  const CONNECTION_DISTANCE = 190
  const PACKET_DISTANCE = 90
  const MOUSE_RADIUS = 300
  const MOUSE_CONNECTION_DISTANCE = 350

  const packetSpriteRef = useRef<HTMLCanvasElement | null>(null)

  // Initialize packet sprite (optimization)
  useEffect(() => {
    const sprite = document.createElement("canvas")
    sprite.width = 24
    sprite.height = 24
    const ctx = sprite.getContext("2d")
    if (ctx) {
      const gradient = ctx.createRadialGradient(12, 12, 0, 12, 12, 12)
      gradient.addColorStop(0, `rgba(${PRIMARY_COLOR_RGB}, 1)`)
      gradient.addColorStop(0.3, `rgba(${PRIMARY_COLOR_RGB}, 0.6)`)
      gradient.addColorStop(0.6, `rgba(${PRIMARY_COLOR_RGB}, 0.2)`)
      gradient.addColorStop(1, "transparent")

      ctx.fillStyle = gradient
      ctx.fillRect(0, 0, 24, 24)

      // Core
      ctx.beginPath()
      ctx.arc(12, 12, 2.5, 0, Math.PI * 2)
      ctx.fillStyle = "#FFFFFF"
      ctx.fill()
    }
    packetSpriteRef.current = sprite
  }, [])

  const spawnDataPacket = useCallback(() => {
    const nodes = nodesRef.current
    if (nodes.length < 2) return false

    // Try multiple times to find a valid connection
    for (let attempt = 0; attempt < 10; attempt++) {
      const fromNode = Math.floor(Math.random() * nodes.length)
      const neighbors: number[] = []

      for (let i = 0; i < nodes.length; i++) {
        if (i === fromNode) continue
        const dx = nodes[fromNode].x - nodes[i].x
        const dy = nodes[fromNode].y - nodes[i].y

        // Bounding box check for performance
        if (Math.abs(dx) > PACKET_DISTANCE || Math.abs(dy) > PACKET_DISTANCE) continue

        const distSq = dx * dx + dy * dy
        // Only spawn packets on "thick" (short distance) connections
        if (distSq < PACKET_DISTANCE * PACKET_DISTANCE) {
          neighbors.push(i)
        }
      }

      if (neighbors.length > 0) {
        // Pick RANDOM neighbor for variety (not just closest)
        const toNode = neighbors[Math.floor(Math.random() * neighbors.length)]

        packetsRef.current.push({
          fromNode,
          toNode,
          progress: 0,
          speed: Math.random() * 0.015 + 0.005,
        })
        return true // Success
      }
    }
    return false // Failed to find valid spot after attempts
  }, [])

  const initNodes = useCallback((width: number, height: number) => {
    // Increased density to ensure geometric shapes form naturally
    const nodeCount = Math.floor((width * height) / 7500)
    const nodes: Node[] = []

    for (let i = 0; i < nodeCount; i++) {
      nodes.push({
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - 0.5) * 0.3,
        vy: (Math.random() - 0.5) * 0.3,
        radius: Math.random() * 1.5 + 1.5,
      })
    }

    nodesRef.current = nodes

    // Reduced initial packets
    for (let i = 0; i < 8; i++) {
      spawnDataPacket()
    }
  }, [spawnDataPacket])

  const updateNodes = useCallback(
    (width: number, height: number) => {
      const nodes = nodesRef.current
      const mouse = mouseRef.current

      for (let i = 0; i < nodes.length; i++) {
        const node = nodes[i]

        // Mouse interaction removed as per request to keep nodes stable
        // The visual connection is handled in the draw function

        // Apply velocity with damping
        node.x += node.vx
        node.y += node.vy
        node.vx *= 0.96
        node.vy *= 0.96

        // Add small random movement
        node.vx += (Math.random() - 0.5) * 0.05
        node.vy += (Math.random() - 0.5) * 0.05

        // Boundary bounce
        if (node.x < 0 || node.x > width) {
          node.vx *= -1
          node.x = Math.max(0, Math.min(width, node.x))
        }
        if (node.y < 0 || node.y > height) {
          node.vy *= -1
          node.y = Math.max(0, Math.min(height, node.y))
        }
      }

      // Update data packets
      const activePackets: DataPacket[] = []

      packetsRef.current.forEach((packet) => {
        packet.progress += packet.speed

        if (packet.progress < 1) {
          activePackets.push(packet)
        }
        // If progress >= 1, the packet dies immediately (single hop)
      })

      packetsRef.current = activePackets

      // Refill packets to keep the network alive
      // Increased count since they die quickly
      let attempts = 0
      while (packetsRef.current.filter(p => !p.isMousePacket).length < 15 && attempts < 20) {
        spawnDataPacket()
        attempts++
      }

      // Rare spawn of mouse interaction packets
      if (mouse.isActive && Math.random() < 0.05) { // 5% chance per frame
        const nodes = nodesRef.current
        // Find nodes connected to mouse
        const connectedNodes: number[] = []

        for (let i = 0; i < nodes.length; i++) {
          const dx = nodes[i].x - mouse.x
          const dy = nodes[i].y - mouse.y
          if (Math.abs(dx) < MOUSE_CONNECTION_DISTANCE && Math.abs(dy) < MOUSE_CONNECTION_DISTANCE) {
            const distSq = dx * dx + dy * dy
            if (distSq < MOUSE_CONNECTION_DISTANCE * MOUSE_CONNECTION_DISTANCE) {
              connectedNodes.push(i)
            }
          }
        }

        if (connectedNodes.length > 0) {
          const targetNodeIdx = connectedNodes[Math.floor(Math.random() * connectedNodes.length)]
          // Spawn packet traveling from Node -> Mouse
          packetsRef.current.push({
            fromNode: targetNodeIdx,
            toNode: -1, // Special flag for mouse destination
            progress: 0,
            speed: 0.03 + Math.random() * 0.02, // Faster than normal packets
            isMousePacket: true,
            startX: nodes[targetNodeIdx].x,
            startY: nodes[targetNodeIdx].y
          })
        }
      }

      // Removed random packet spawning to keep visual clean
    },
    [spawnDataPacket],
  )

  const draw = useCallback((ctx: CanvasRenderingContext2D, width: number, height: number) => {
    const nodes = nodesRef.current
    const packets = packetsRef.current
    const mouse = mouseRef.current

    // Clear canvas
    ctx.fillStyle = "#000000"
    ctx.fillRect(0, 0, width, height)

    ctx.lineCap = "round"

    // Pre-allocated batch arrays (reused each frame to avoid GC pressure)
    const thickBatches: number[][] = Array.from({ length: 11 }, () => [])
    const thinBatches: number[][] = Array.from({ length: 11 }, () => [])
    const mouseBatches: number[][] = Array.from({ length: 11 }, () => [])

    for (let i = 0; i < nodes.length; i++) {
      // Draw connections to mouse
      if (mouse.isActive) {
        const dx = nodes[i].x - mouse.x
        const dy = nodes[i].y - mouse.y

        // Use a larger connection distance for the mouse to create new long-range links
        if (Math.abs(dx) < MOUSE_CONNECTION_DISTANCE && Math.abs(dy) < MOUSE_CONNECTION_DISTANCE) {
          const distanceSq = dx * dx + dy * dy
          const connectionDistSq = MOUSE_CONNECTION_DISTANCE * MOUSE_CONNECTION_DISTANCE

          if (distanceSq < connectionDistSq) {
            const distance = Math.sqrt(distanceSq)
            const opacity = Math.pow(1 - distance / MOUSE_CONNECTION_DISTANCE, 1.5)

            // Batch mouse connection
            const opacityLevel = Math.floor(opacity * 10)
            if (opacityLevel > 0) {
              mouseBatches[opacityLevel].push(nodes[i].x, nodes[i].y, mouse.x, mouse.y)
            }
          }
        }
      }

      for (let j = i + 1; j < nodes.length; j++) {
        const nodeA = nodes[i]
        const nodeB = nodes[j]
        const dx = nodeA.x - nodeB.x
        const dy = nodeA.y - nodeB.y

        // Bounding box optimization
        if (Math.abs(dx) > CONNECTION_DISTANCE || Math.abs(dy) > CONNECTION_DISTANCE) continue

        const distanceSq = dx * dx + dy * dy
        const connectionDistSq = CONNECTION_DISTANCE * CONNECTION_DISTANCE

        if (distanceSq < connectionDistSq) {
          const distance = Math.sqrt(distanceSq)
          const opacity = Math.pow(1 - distance / CONNECTION_DISTANCE, 1.5)
          const opacityLevel = Math.floor(opacity * 10)

          if (opacityLevel > 0) {
            if (distance < PACKET_DISTANCE) {
              thickBatches[opacityLevel].push(nodeA.x, nodeA.y, nodeB.x, nodeB.y)
            } else {
              thinBatches[opacityLevel].push(nodeA.x, nodeA.y, nodeB.x, nodeB.y)
            }
          }
        }
      }
    }

    // Execute Batched Draws
    ctx.strokeStyle = `rgb(${PRIMARY_COLOR_RGB})`

    // Draw Thin Lines
    ctx.lineWidth = 0.8
    for (let i = 1; i <= 10; i++) {
      if (thinBatches[i].length === 0) continue
      ctx.globalAlpha = (i / 10) * 0.7 // Max 0.7 opacity
      ctx.beginPath()
      const batch = thinBatches[i]
      for (let k = 0; k < batch.length; k += 4) {
        ctx.moveTo(batch[k], batch[k + 1])
        ctx.lineTo(batch[k + 2], batch[k + 3])
      }
      ctx.stroke()
    }

    // Draw Thick Lines
    ctx.lineWidth = 2.5
    for (let i = 1; i <= 10; i++) {
      if (thickBatches[i].length === 0) continue
      ctx.globalAlpha = (i / 10) * 0.9 // Max 0.9 opacity
      ctx.beginPath()
      const batch = thickBatches[i]
      for (let k = 0; k < batch.length; k += 4) {
        ctx.moveTo(batch[k], batch[k + 1])
        ctx.lineTo(batch[k + 2], batch[k + 3])
      }
      ctx.stroke()
    }

    // Draw Mouse Lines
    ctx.lineWidth = 3.5
    for (let i = 1; i <= 10; i++) {
      if (mouseBatches[i].length === 0) continue
      ctx.globalAlpha = (i / 10) * 0.8 // Max 0.8 opacity
      ctx.beginPath()
      const batch = mouseBatches[i]
      for (let k = 0; k < batch.length; k += 4) {
        ctx.moveTo(batch[k], batch[k + 1])
        ctx.lineTo(batch[k + 2], batch[k + 3])
      }
      ctx.stroke()
    }

    // Reset Context
    ctx.globalAlpha = 1.0
    ctx.shadowBlur = 0

    for (const packet of packets) {
      let x, y

      if (packet.isMousePacket && mouse.isActive) {
        const fromNode = nodes[packet.fromNode]
        if (!fromNode) continue
        // Travel to current mouse position
        x = fromNode.x + (mouse.x - fromNode.x) * packet.progress
        y = fromNode.y + (mouse.y - fromNode.y) * packet.progress
      } else {
        const fromNode = nodes[packet.fromNode]
        const toNode = nodes[packet.toNode]
        if (!fromNode || !toNode) continue

        x = fromNode.x + (toNode.x - fromNode.x) * packet.progress
        y = fromNode.y + (toNode.y - fromNode.y) * packet.progress
      }

      // Draw trail
      const trailLength = 0.15
      for (let t = 0; t < 5; t++) {
        const trailProgress = packet.progress - (t * trailLength) / 5
        if (trailProgress < 0) continue

        let tx, ty
        if (packet.isMousePacket && mouse.isActive) {
          const fromNode = nodes[packet.fromNode]
          tx = fromNode.x + (mouse.x - fromNode.x) * trailProgress
          ty = fromNode.y + (mouse.y - fromNode.y) * trailProgress
        } else {
          const fromNode = nodes[packet.fromNode]
          const toNode = nodes[packet.toNode]
          // Safety check for normal packets
          if (!fromNode || !toNode) continue
          tx = fromNode.x + (toNode.x - fromNode.x) * trailProgress
          ty = fromNode.y + (toNode.y - fromNode.y) * trailProgress
        }

        const trailOpacity = (1 - t / 5) * 0.5

        ctx.beginPath()
        ctx.arc(tx, ty, 3 - t * 0.4, 0, Math.PI * 2)
        ctx.fillStyle = `rgba(${PRIMARY_COLOR_RGB}, ${trailOpacity})`
        ctx.fill()
      }

      // Packet glow
      if (packetSpriteRef.current) {
        // Draw pre-rendered sprite centered
        ctx.drawImage(packetSpriteRef.current, x - 12, y - 12)
      } else {
        // Fallback if sprite not ready
        const gradient = ctx.createRadialGradient(x, y, 0, x, y, 12)
        gradient.addColorStop(0, `rgba(${PRIMARY_COLOR_RGB}, 1)`)
        gradient.addColorStop(0.3, `rgba(${PRIMARY_COLOR_RGB}, 0.6)`)
        gradient.addColorStop(0.6, `rgba(${PRIMARY_COLOR_RGB}, 0.2)`)
        gradient.addColorStop(1, "transparent")

        ctx.beginPath()
        ctx.arc(x, y, 12, 0, Math.PI * 2)
        ctx.fillStyle = gradient
        ctx.fill()

        // Packet core - energy point
        ctx.beginPath()
        ctx.arc(x, y, 2.5, 0, Math.PI * 2)
        ctx.fillStyle = "#FFFFFF"
        ctx.fill()
      }
    }

    // Draw nodes
    for (const node of nodes) {
      // Simplified node drawing - solid color only
      ctx.beginPath()
      ctx.arc(node.x, node.y, node.radius, 0, Math.PI * 2)
      ctx.fillStyle = PRIMARY_COLOR
      ctx.fill()
    }
  }, [])

  // Store latest functions in refs for stable animate loop
  const updateNodesRef = useRef(updateNodes)
  const drawRef = useRef(draw)
  useEffect(() => { updateNodesRef.current = updateNodes }, [updateNodes])
  useEffect(() => { drawRef.current = draw }, [draw])

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return

    // Capture initial aspect ratio once (width / height) for stable height calc
    if (!initialAspectRef.current) {
      initialAspectRef.current = window.innerHeight / window.innerWidth
    }

    let resizeTimeout: NodeJS.Timeout

    const handleResize = () => {
      clearTimeout(resizeTimeout)
      resizeTimeout = setTimeout(() => {
        const width = window.innerWidth
        // Width-based height: avoids mobile address bar fluctuations
        const height = Math.round(width * initialAspectRef.current)

        const prevWidth = dimensionsRef.current.width

        // Skip if only height changed (mobile address bar toggle)
        if (prevWidth === width && dimensionsRef.current.height > 0) return

        canvas.width = width
        canvas.height = height

        // Scale existing nodes proportionally on genuine width change,
        // instead of re-creating them from scratch
        if (prevWidth > 0 && nodesRef.current.length > 0) {
          const scaleX = width / prevWidth
          const scaleY = height / dimensionsRef.current.height
          for (const node of nodesRef.current) {
            node.x *= scaleX
            node.y *= scaleY
          }
          dimensionsRef.current = { width, height }
        } else {
          dimensionsRef.current = { width, height }
          initNodes(width, height)
        }
      }, 100)
      resizeTimeoutRef.current = resizeTimeout
    }

    // Attach listeners to window for full-screen interactivity
    const handleMouseMove = (e: MouseEvent) => {
      mouseRef.current = { x: e.clientX, y: e.clientY, isActive: true }
    }

    const handleMouseLeave = () => {
      mouseRef.current.isActive = false
    }

    const handleTouchMove = (e: TouchEvent) => {
      if (e.touches.length > 0) {
        mouseRef.current = {
          x: e.touches[0].clientX,
          y: e.touches[0].clientY,
          isActive: true,
        }
      }
    }

    const handleTouchStart = (e: TouchEvent) => {
      if (e.touches.length > 0) {
        mouseRef.current = {
          x: e.touches[0].clientX,
          y: e.touches[0].clientY,
          isActive: true,
        }
      }
    }

    const handleTouchEnd = (e: TouchEvent) => {
      if (e.touches.length === 0) {
        mouseRef.current.isActive = false
      }
    }

    // Animation loop (inlined to avoid self-referencing useCallback)
    const animate = () => {
      const ctx = canvas.getContext("2d")
      if (!ctx) return

      const { width, height } = dimensionsRef.current

      updateNodesRef.current(width, height)
      drawRef.current(ctx, width, height)

      animationRef.current = requestAnimationFrame(animate)
    }

    handleResize()
    window.addEventListener("resize", handleResize)
    // Global event listeners
    window.addEventListener("mousemove", handleMouseMove)
    document.addEventListener("mouseleave", handleMouseLeave) // Document leave handles window exit better
    window.addEventListener("touchmove", handleTouchMove, { passive: true })
    window.addEventListener("touchstart", handleTouchStart, { passive: true })
    window.addEventListener("touchend", handleTouchEnd)

    animationRef.current = requestAnimationFrame(animate)

    return () => {
      window.removeEventListener("resize", handleResize)
      window.removeEventListener("mousemove", handleMouseMove)
      document.removeEventListener("mouseleave", handleMouseLeave)
      window.removeEventListener("touchmove", handleTouchMove)
      window.removeEventListener("touchstart", handleTouchStart)
      window.removeEventListener("touchend", handleTouchEnd)
      cancelAnimationFrame(animationRef.current)
      if (resizeTimeoutRef.current) clearTimeout(resizeTimeoutRef.current)
    }
  }, [initNodes])

  return (
    <motion.canvas
      ref={canvasRef}
      className="fixed inset-0 z-0"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 1.5, ease: "easeOut" }}
      style={{ background: "#000000", touchAction: "none" }}
    />
  )
}
