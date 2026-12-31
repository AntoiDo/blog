import { ref } from 'vue'

/**
 * Risograph / Indie Zine Discrete Page Transition Engine
 *
 * Implements Section 4 of PRINCIPLE.md:
 * - Zero smooth easing or soft fades; strictly mechanical stepped frames
 * - Phase 1 (Collapse, 120ms): in-place descending ASCII density decay on [data-morph]
 *   and steps(3) hard double-blink cut-out on [data-snap] blocks
 * - Phase 2 (Decode, 220ms): instant 1px skeleton snap-in + left-to-right stepped
 *   ASCII noise -> real text decode on [data-morph]
 * - Strict protection: never scrambles anything inside .article-prose
 */

export const isTransitioning = ref(false)
export const transitionPulse = ref(0)

const COLLAPSE_TIERS = [
  ['@', '#', 'M', 'W', 'Q'],
  ['/', '\\', '+', '=', '7'],
  [':', ';', '.', ','],
  [' '],
]

const DECODE_NOISE = ['/', '@', '#', 'M', '\\', '+', '7', ':', ';']

let navGeneration = 0
const activeTimers = new Set<number>()
const pendingRestores = new Map<HTMLElement, string>()
const decodedInGen = new WeakMap<HTMLElement, number>()

function prefersReducedMotion(): boolean {
  return (
    typeof window !== 'undefined' &&
    window.matchMedia &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches
  )
}

function schedule(fn: () => void, ms: number): number {
  const id = window.setTimeout(() => {
    activeTimers.delete(id)
    fn()
  }, ms)
  activeTimers.add(id)
  return id
}

export function cancelActiveTransitions(): void {
  for (const id of activeTimers) {
    window.clearTimeout(id)
  }
  activeTimers.clear()

  for (const [el, original] of pendingRestores.entries()) {
    el.textContent = original
    el.style.minHeight = ''
  }
  pendingRestores.clear()
}

export function bumpNavigationGeneration(): number {
  navGeneration += 1
  return navGeneration
}

function getMorphTargets(root: HTMLElement): HTMLElement[] {
  const all = Array.from(root.querySelectorAll<HTMLElement>('[data-morph]'))
  return all.filter((el) => {
    // Iron rule: never touch long-form reading prose
    if (el.closest('.article-prose')) return false
    // Only operate on leaf text elements so we never destroy nested Vue nodes
    if (el.children.length > 0) return false
    const text = el.textContent ?? ''
    return text.trim().length > 0
  })
}

function pickGlyph(pool: string[], seed: number): string {
  return pool[Math.abs(seed) % pool.length]
}

function morphStringToTier(source: string, tierIdx: number, salt: number): string {
  const pool = COLLAPSE_TIERS[Math.min(tierIdx, COLLAPSE_TIERS.length - 1)]
  let out = ''
  for (let i = 0; i < source.length; i++) {
    const ch = source[i]
    if (ch === ' ' || ch === '\n' || ch === '\t') {
      out += ch
    } else {
      out += pickGlyph(pool, i * 7 + salt + tierIdx * 13)
    }
  }
  return out
}

function buildDecodeFrame(source: string, progress: number, tick: number): string {
  const len = source.length
  const revealCount = Math.floor(len * progress)
  const edgeSpan = Math.max(2, Math.min(5, Math.ceil(len * 0.16)))
  let out = ''

  for (let i = 0; i < len; i++) {
    const ch = source[i]
    if (ch === ' ' || ch === '\n' || ch === '\t') {
      out += ch
      continue
    }
    if (i < revealCount) {
      out += ch
    } else if (i < revealCount + edgeSpan) {
      out += pickGlyph(DECODE_NOISE, i * 11 + tick * 17)
    } else {
      // Sparse leading-noise tail before sweep reaches this character
      const sparse = tick === 0 ? ['/', '@', '#'] : ['/', ':', '.']
      out += pickGlyph(sparse, i * 5 + tick * 9)
    }
  }
  return out
}

/**
 * Phase 1: Exit Collapse (~120ms)
 * - [data-morph] text decays in-place through descending ASCII density tiers
 * - [data-snap] non-text blocks hard-blink out via CSS steps(3)
 */
export function collapseView(root: HTMLElement, durationMs = 120): Promise<void> {
  if (prefersReducedMotion()) {
    return Promise.resolve()
  }

  cancelActiveTransitions()
  const gen = bumpNavigationGeneration()
  isTransitioning.value = true
  transitionPulse.value += 1

  const targets = getMorphTargets(root)
  const snapshots = targets.map((el) => {
    const text = el.textContent ?? ''
    const rect = el.getBoundingClientRect()
    if (rect.height > 0) {
      el.style.minHeight = `${rect.height}px`
    }
    pendingRestores.set(el, text)
    return { el, text }
  })

  // Trigger CSS steps(3) hard double-blink cut-out on non-text blocks
  root.classList.add('riso-exiting')

  const totalSteps = COLLAPSE_TIERS.length // 4 discrete frames
  const stepMs = Math.max(20, Math.floor(durationMs / totalSteps))

  return new Promise((resolve) => {
    for (let step = 0; step < totalSteps; step++) {
      schedule(() => {
        if (gen !== navGeneration) return
        for (let i = 0; i < snapshots.length; i++) {
          const { el, text } = snapshots[i]
          el.textContent = morphStringToTier(text, step, i * 3)
        }
      }, step * stepMs)
    }

    schedule(() => {
      root.classList.remove('riso-exiting')
      for (const { el } of snapshots) {
        pendingRestores.delete(el)
        el.style.minHeight = ''
      }
      resolve()
    }, durationMs)
  })
}

/**
 * Phase 2: Enter Decode (~220ms)
 * - 1px blue skeleton snaps in immediately
 * - [data-morph] structural text decodes left-to-right from ASCII noise to real text
 */
export function decodeView(
  root: HTMLElement,
  durationMs = 220,
  onlyWhileTransitioning = false
): Promise<void> {
  if (prefersReducedMotion()) {
    isTransitioning.value = false
    return Promise.resolve()
  }

  if (onlyWhileTransitioning && !isTransitioning.value) {
    return Promise.resolve()
  }

  const gen = navGeneration
  const targets = getMorphTargets(root).filter((el) => decodedInGen.get(el) !== gen)

  if (targets.length === 0) {
    return Promise.resolve()
  }

  const snapshots = targets.map((el) => {
    const text = el.textContent ?? ''
    const rect = el.getBoundingClientRect()
    if (rect.height > 0) {
      el.style.minHeight = `${rect.height}px`
    }
    decodedInGen.set(el, gen)
    pendingRestores.set(el, text)
    return { el, text }
  })

  // Immediate initial ASCII noise frame (tick 0)
  for (let i = 0; i < snapshots.length; i++) {
    const { el, text } = snapshots[i]
    el.textContent = buildDecodeFrame(text, 0, 0)
  }

  const totalTicks = 7
  const tickMs = Math.max(24, Math.floor(durationMs / totalTicks))

  return new Promise((resolve) => {
    for (let tick = 1; tick < totalTicks; tick++) {
      schedule(() => {
        if (gen !== navGeneration) return
        const progress = tick / totalTicks
        for (let i = 0; i < snapshots.length; i++) {
          const { el, text } = snapshots[i]
          el.textContent = buildDecodeFrame(text, progress, tick)
        }
      }, tick * tickMs)
    }

    schedule(() => {
      if (gen !== navGeneration) {
        resolve()
        return
      }
      for (const { el, text } of snapshots) {
        el.textContent = text
        el.style.minHeight = ''
        pendingRestores.delete(el)
      }
      resolve()
    }, durationMs)
  })
}

export function finishTransition(): void {
  isTransitioning.value = false
}
