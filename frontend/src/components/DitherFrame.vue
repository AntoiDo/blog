<script setup lang="ts">
import { onMounted, ref } from 'vue'

/**
 * Pure 1-bit Bayer 4x4 ordered bitmap dithering frame for the Hero banner corners.
 * Renders crisp discrete #0B4F9C cobalt pixels with zero CSS gradients or blur.
 */
const canvasRef = ref<HTMLCanvasElement | null>(null)

const BAYER_4X4 = [
  [0, 8, 2, 10],
  [12, 4, 14, 6],
  [3, 11, 1, 9],
  [15, 7, 13, 5],
]

function hash2d(x: number, y: number): number {
  const n = Math.sin(x * 127.1 + y * 311.7) * 43758.5453
  return n - Math.floor(n)
}

function drawDitherFrame() {
  const canvas = canvasRef.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')
  if (!ctx) return

  // Logical low-res bitmap grid scaled 2x cleanly via CSS pixelated rendering
  const W = 720
  const H = 284
  canvas.width = W
  canvas.height = H

  const img = ctx.createImageData(W, H)
  const data = img.data

  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      // Normalized distances from nearest left/right & top/bottom edges
      const nx = Math.min(x, W - 1 - x) / W
      const ny = Math.min(y, H - 1 - y) / H

      // Hug outer 4 corners tightly so left-side hero metadata stays cleanly on #F5F4EF paper
      const isLeft = x < W * 0.5
      const xScale = isLeft ? 7.8 : 5.4
      const yScale = isLeft ? 3.9 : 3.0
      const cornerDist = Math.hypot(nx * xScale, ny * yScale)
      let density = Math.max(0, 1.0 - cornerDist * 1.18)

      // Subtle hairline bitmap edge scatter along far outer edges (~2.5% width)
      const sideEdge = Math.max(0, 1.0 - nx * 44.0) * 0.38
      const bottomBand = ny < 0.09 ? Math.max(0, 1.0 - nx * (isLeft ? 10.5 : 7.0)) * (1.0 - ny / 0.09) * 0.68 : 0
      density = Math.min(0.95, Math.max(density, sideEdge, bottomBand))

      // Slight organic paper grain jitter so edges look like Risograph stencil ink
      if (density > 0.03) {
        const noise = (hash2d(Math.floor(x / 3), Math.floor(y / 3)) - 0.5) * 0.2
        density = Math.max(0, Math.min(1, density + noise))
      }

      const threshold = (BAYER_4X4[y & 3][x & 3] + 0.5) / 16.0
      const idx = (y * W + x) * 4

      if (density > threshold) {
        // Pure cobalt blue #0B4F9C
        data[idx] = 11
        data[idx + 1] = 79
        data[idx + 2] = 156
        data[idx + 3] = 255
      } else {
        data[idx + 3] = 0
      }
    }
  }

  ctx.putImageData(img, 0, 0)
}

onMounted(() => {
  drawDitherFrame()
})
</script>

<template>
  <canvas ref="canvasRef" class="dither-canvas" aria-hidden="true" />
</template>

<style scoped>
.dither-canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  image-rendering: pixelated;
  image-rendering: crisp-edges;
  pointer-events: none;
  z-index: 1;
}
</style>
