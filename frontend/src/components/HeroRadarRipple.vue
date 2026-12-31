<script setup lang="ts">
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'

const props = defineProps<{
  asciiArt: string
  bannerEl: HTMLElement | null
  preEl: HTMLElement | null
}>()

const canvasRef = ref<HTMLCanvasElement | null>(null)

interface Ripple {
  x: number
  y: number
  radius: number
  maxRadius: number
  speed: number
  bandWidth: number
  seed: number
}

interface RowSpan {
  minCol: number
  maxCol: number
}

// Radar grid & mechanical motion constants
const CELL_W = 10
const CELL_H = 14
const FRAME_INTERVAL_MS = 58 // ~17.2 FPS (within 16–18 FPS target)
const MAX_ALPHA = 0.08 // Ultra-subtle cobalt ink cap
const HOVER_DIST_PX = 24
const HOVER_INTERVAL_MS = 90
const MAX_RIPPLES = 12
const HORIZONTAL_PAD_COLS = 2

const EARLY_GLYPHS = [
  'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'k', 'm', 'n', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z',
  'A', 'C', 'E', 'F', 'H', 'K', 'M', 'N', 'R', 'S', 'T', 'X', 'Z',
  '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '+', '/', '\\', '#',
]
const MID_GLYPHS = [
  'a', 'c', 'e', 'g', 'i', 'j', 'l', 'n', 'o', 'r', 's', 't', 'u', 'v', 'x', 'z',
  '0', '1', '4', '7', ':', ';', '-', '=', '/', '\\', '+',
]
const LATE_GLYPHS = ['i', 'l', 'r', 'c', 'o', ':', ';', '·', '.', ',', '\'']

let ctx: CanvasRenderingContext2D | null = null
let cssW = 0
let cssH = 0
let gridCols = 0
let gridRows = 0
let silhouetteMask = new Uint8Array(0)

const ripples: Ripple[] = []
let rafId: number | null = null
let lastFrameTs = 0
let frameTick = 0

let lastEmitX = -9999
let lastEmitY = -9999
let lastEmitTs = 0
let isInside = false
let resizeObserver: ResizeObserver | null = null

function prefersReducedMotion(): boolean {
  return (
    typeof window !== 'undefined' &&
    window.matchMedia &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches
  )
}

function hashInt(a: number, b: number, c: number): number {
  let h = (a * 374761393 + b * 668265263 + c * 1442695041) | 0
  h = ((h ^ (h >> 13)) * 1274126177) | 0
  return ((h ^ (h >> 16)) >>> 0) / 4294967296
}

function parseRowSpans(art: string): { spans: Array<RowSpan | null>; totalCols: number; totalRows: number } {
  if (!art) return { spans: [], totalCols: 0, totalRows: 0 }
  const lines = art.split(/\r?\n/)
  let totalCols = 0
  const spans: Array<RowSpan | null> = []

  for (const line of lines) {
    if (line.length > totalCols) totalCols = line.length
    let minCol = -1
    let maxCol = -1
    for (let i = 0; i < line.length; i++) {
      const ch = line[i]
      if (ch !== ' ' && ch !== '\t') {
        if (minCol === -1) minCol = i
        maxCol = i
      }
    }
    spans.push(minCol === -1 ? null : { minCol, maxCol })
  }

  return { spans, totalCols, totalRows: lines.length }
}

function rebuildMask() {
  silhouetteMask = new Uint8Array(gridCols * gridRows)
  if (!props.bannerEl || !props.preEl || !props.asciiArt) return

  const { spans, totalCols, totalRows } = parseRowSpans(props.asciiArt)
  if (totalCols === 0 || totalRows === 0) return

  const bannerRect = props.bannerEl.getBoundingClientRect()
  const preRect = props.preEl.getBoundingClientRect()
  if (preRect.width <= 0 || preRect.height <= 0) return

  const preLeft = preRect.left - bannerRect.left
  const preTop = preRect.top - bannerRect.top
  const charW = preRect.width / totalCols
  const rowH = preRect.height / totalRows

  for (let gy = 0; gy < gridRows; gy++) {
    const py = gy * CELL_H + CELL_H * 0.5
    const baseRow = Math.floor((py - preTop) / rowH)
    if (baseRow < -1 || baseRow > totalRows) continue

    // Check current row plus ±1 row vertical safety margin
    let rowMinX = Infinity
    let rowMaxX = -Infinity
    for (let dr = -1; dr <= 1; dr++) {
      const r = baseRow + dr
      if (r < 0 || r >= totalRows) continue
      const span = spans[r]
      if (!span) continue
      const x0 = preLeft + (span.minCol - HORIZONTAL_PAD_COLS) * charW
      const x1 = preLeft + (span.maxCol + 1 + HORIZONTAL_PAD_COLS) * charW
      if (x0 < rowMinX) rowMinX = x0
      if (x1 > rowMaxX) rowMaxX = x1
    }

    if (rowMinX > rowMaxX) continue

    const startGx = Math.max(0, Math.floor(rowMinX / CELL_W))
    const endGx = Math.min(gridCols - 1, Math.ceil(rowMaxX / CELL_W))
    const rowOffset = gy * gridCols
    for (let gx = startGx; gx <= endGx; gx++) {
      silhouetteMask[rowOffset + gx] = 1
    }
  }
}

function resizeCanvas() {
  const canvas = canvasRef.value
  const banner = props.bannerEl
  if (!canvas || !banner) return

  const rect = banner.getBoundingClientRect()
  cssW = Math.max(1, Math.floor(rect.width))
  cssH = Math.max(1, Math.floor(rect.height))

  const dpr = Math.min(window.devicePixelRatio || 1, 2)
  canvas.width = Math.round(cssW * dpr)
  canvas.height = Math.round(cssH * dpr)

  ctx = canvas.getContext('2d')
  if (ctx) {
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    ctx.font = '600 11px "JetBrains Mono", "Cascadia Mono", "Consolas", monospace'
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
  }

  gridCols = Math.ceil(cssW / CELL_W)
  gridRows = Math.ceil(cssH / CELL_H)
  rebuildMask()
}

function emitRipple(x: number, y: number, isClick = false) {
  if (prefersReducedMotion()) return
  if (ripples.length >= MAX_RIPPLES) {
    ripples.shift()
  }
  ripples.push({
    x,
    y,
    radius: 8,
    maxRadius: isClick ? 236 : 196,
    speed: isClick ? 275 : 235,
    bandWidth: isClick ? 30 : 24,
    seed: (frameTick * 31 + Math.round(x) * 7 + Math.round(y) * 13) | 0,
  })
  ensureLoopRunning()
}

function stopLoop() {
  if (rafId !== null) {
    window.cancelAnimationFrame(rafId)
    rafId = null
  }
  if (ctx) {
    ctx.clearRect(0, 0, cssW, cssH)
  }
}

function ensureLoopRunning() {
  if (rafId !== null) return
  lastFrameTs = performance.now() - FRAME_INTERVAL_MS
  rafId = window.requestAnimationFrame(tick)
}

function tick(now: number) {
  if (ripples.length === 0) {
    stopLoop()
    return
  }

  const elapsed = now - lastFrameTs
  if (elapsed < FRAME_INTERVAL_MS) {
    rafId = window.requestAnimationFrame(tick)
    return
  }

  // Clamp dt to avoid giant jumps if tab was backgrounded
  const dtSec = Math.min(elapsed, 120) / 1000
  lastFrameTs = now
  frameTick += 1

  // Advance ripples and prune finished ones
  for (let i = ripples.length - 1; i >= 0; i--) {
    ripples[i].radius += ripples[i].speed * dtSec
    if (ripples[i].radius >= ripples[i].maxRadius) {
      ripples.splice(i, 1)
    }
  }

  if (ripples.length === 0) {
    stopLoop()
    return
  }

  renderFrame()
  rafId = window.requestAnimationFrame(tick)
}

function renderFrame() {
  if (!ctx) return
  ctx.clearRect(0, 0, cssW, cssH)

  // Quantize to 4 discrete mechanical opacity buckets <= 0.08
  // Bucket 1: 0.02, Bucket 2: 0.04, Bucket 3: 0.06, Bucket 4: 0.08
  const buckets: Array<Array<{ ch: string; x: number; y: number }>> = [[], [], [], []]

  for (let rIdx = 0; rIdx < ripples.length; rIdx++) {
    const rp = ripples[rIdx]
    const progress = rp.radius / rp.maxRadius // 0 -> 1
    const baseFade = Math.max(0, 1 - progress)

    const outerR = rp.radius + rp.bandWidth * 0.5
    const innerR = Math.max(0, rp.radius - rp.bandWidth * 0.5)

    const minGx = Math.max(0, Math.floor((rp.x - outerR) / CELL_W))
    const maxGx = Math.min(gridCols - 1, Math.ceil((rp.x + outerR) / CELL_W))
    const minGy = Math.max(0, Math.floor((rp.y - outerR) / CELL_H))
    const maxGy = Math.min(gridRows - 1, Math.ceil((rp.y + outerR) / CELL_H))

    for (let gy = minGy; gy <= maxGy; gy++) {
      const rowOffset = gy * gridCols
      const py = gy * CELL_H + CELL_H * 0.5
      const dy = py - rp.y

      for (let gx = minGx; gx <= maxGx; gx++) {
        // MODE 3: Strictly skip any cell inside the solid portrait silhouette mask
        if (silhouetteMask[rowOffset + gx] === 1) continue

        const px = gx * CELL_W + CELL_W * 0.5
        const dx = px - rp.x
        const dist = Math.hypot(dx, dy)

        if (dist < innerR || dist > outerR) continue

        // Ring crest factor: 1 at wave peak, linearly decaying to 0 at band edges
        const bandOffset = Math.abs(dist - rp.radius) / (rp.bandWidth * 0.5)
        const ringStrength = Math.max(0, 1 - bandOffset)

        // Discrete noise flicker along the wave crest for terminal radar texture
        const noise = hashInt(gx, gy, frameTick + rp.seed)
        if (noise < 0.24 + progress * 0.34) continue

        const rawAlpha = MAX_ALPHA * baseFade * (0.45 + 0.55 * ringStrength)
        if (rawAlpha < 0.012) continue

        // Quantize into 4 discrete steps (0.02, 0.04, 0.06, 0.08)
        const bucketIdx = Math.min(3, Math.max(0, Math.floor((rawAlpha / MAX_ALPHA) * 4 - 0.001)))

        // Character morphs by radial expansion stage and mutates every mechanical tick
        const glyphPool =
          progress < 0.36 ? EARLY_GLYPHS : progress < 0.72 ? MID_GLYPHS : LATE_GLYPHS
        const charRand = hashInt(gx + 19, gy + 37, frameTick * 17 + rp.seed + rIdx * 29)
        const ch = glyphPool[Math.floor(charRand * glyphPool.length) % glyphPool.length]

        buckets[bucketIdx].push({ ch, x: px, y: py })
      }
    }
  }

  const bucketAlphas = [0.02, 0.04, 0.06, 0.08]
  for (let b = 0; b < 4; b++) {
    const items = buckets[b]
    if (items.length === 0) continue
    ctx.fillStyle = `rgba(11, 79, 156, ${bucketAlphas[b]})`
    for (let i = 0; i < items.length; i++) {
      const it = items[i]
      ctx.fillText(it.ch, it.x, it.y)
    }
  }
}

function onPointerMove(ev: MouseEvent) {
  const banner = props.bannerEl
  if (!banner) return
  const rect = banner.getBoundingClientRect()
  const x = ev.clientX - rect.left
  const y = ev.clientY - rect.top

  const now = performance.now()
  if (!isInside) {
    isInside = true
    lastEmitX = x
    lastEmitY = y
    lastEmitTs = now
    emitRipple(x, y, false)
    return
  }

  const dist = Math.hypot(x - lastEmitX, y - lastEmitY)
  if (dist >= HOVER_DIST_PX || (now - lastEmitTs >= HOVER_INTERVAL_MS && dist >= 4)) {
    lastEmitX = x
    lastEmitY = y
    lastEmitTs = now
    emitRipple(x, y, false)
  }
}

function onPointerLeave() {
  isInside = false
  lastEmitX = -9999
  lastEmitY = -9999
}

function onBannerClick(ev: MouseEvent) {
  const banner = props.bannerEl
  if (!banner) return
  // Avoid firing pulse if user dragged to select text or clicked interactive controls
  const sel = window.getSelection()?.toString()
  if (sel && sel.length > 0) return
  const target = ev.target as HTMLElement | null
  if (target && target.closest('a, button, input, textarea')) return

  const rect = banner.getBoundingClientRect()
  emitRipple(ev.clientX - rect.left, ev.clientY - rect.top, true)
}

function attachListeners(el: HTMLElement | null, prev?: HTMLElement | null) {
  if (prev) {
    prev.removeEventListener('mousemove', onPointerMove)
    prev.removeEventListener('mouseleave', onPointerLeave)
    prev.removeEventListener('click', onBannerClick)
  }
  if (el) {
    el.addEventListener('mousemove', onPointerMove, { passive: true })
    el.addEventListener('mouseleave', onPointerLeave, { passive: true })
    el.addEventListener('click', onBannerClick)
  }
}

function onWindowResize() {
  resizeCanvas()
}

watch(
  () => props.bannerEl,
  (next, prev) => {
    attachListeners(next, prev)
    if (resizeObserver) {
      resizeObserver.disconnect()
      if (next) resizeObserver.observe(next)
    }
    nextTick(() => resizeCanvas())
  }
)

watch(
  () => [props.asciiArt, props.preEl],
  () => {
    nextTick(() => rebuildMask())
  }
)

onMounted(() => {
  attachListeners(props.bannerEl)
  window.addEventListener('resize', onWindowResize, { passive: true })
  if (typeof ResizeObserver !== 'undefined') {
    resizeObserver = new ResizeObserver(() => resizeCanvas())
    if (props.bannerEl) resizeObserver.observe(props.bannerEl)
  }
  nextTick(() => resizeCanvas())
})

onBeforeUnmount(() => {
  stopLoop()
  attachListeners(null, props.bannerEl)
  window.removeEventListener('resize', onWindowResize)
  resizeObserver?.disconnect()
})
</script>

<template>
  <canvas ref="canvasRef" class="radar-ripple-canvas" aria-hidden="true" />
</template>

<style scoped>
.radar-ripple-canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 2;
}
</style>
