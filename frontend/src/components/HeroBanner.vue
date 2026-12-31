<script setup lang="ts">
import { ref } from 'vue'
import DitherFrame from './DitherFrame.vue'
import HeroRadarRipple from './HeroRadarRipple.vue'

defineProps<{
  heroTitle: string
  heroSubtitle: string
  heroDescription: string
  heroEst: string
  heroTag: string
  asciiArt: string
  asciiMeta?: string
}>()

const bannerRef = ref<HTMLElement | null>(null)
const preRef = ref<HTMLElement | null>(null)
</script>

<template>
  <section ref="bannerRef" class="hero-banner" aria-label="Blog Hero">
    <DitherFrame data-snap />
    <HeroRadarRipple
      data-snap
      :ascii-art="asciiArt"
      :banner-el="bannerRef"
      :pre-el="preRef"
    />

    <div class="hero-inner">
      <!-- Right / Background Layer: Step-1 Cobalt-Blue Portrait ASCII Art -->
      <div
        class="hero-ascii-layer"
        data-snap
        aria-label="Portrait ASCII Art generated from ascii-heroine.jpeg"
      >
        <pre v-if="asciiArt" ref="preRef" class="hero-ascii-pre">{{ asciiArt }}</pre>
        <div v-else class="hero-ascii-loading mono">[ LOADING PORTRAIT_ASCII // ... ]</div>
      </div>

      <!-- Left Foreground Layer: Bold Crimson Riso Overprint Typography -->
      <div class="hero-copy-layer">
        <h1 class="hero-title" data-morph>{{ heroTitle }}</h1>
        <p class="hero-subtitle" data-morph>{{ heroSubtitle }}</p>
        <p class="hero-description" data-morph>{{ heroDescription }}</p>
      </div>
    </div>
  </section>
</template>

<style scoped>
.hero-banner {
  position: relative;
  width: 100%;
  height: 568px;
  background-color: var(--bg-paper);
  border-bottom: var(--border-ink);
  overflow: hidden;
}

.hero-inner {
  position: relative;
  max-width: var(--page-max-width);
  height: 100%;
  margin: 0 auto;
}

/* Right / Background ASCII Portrait Layer */
.hero-ascii-layer {
  position: absolute;
  top: 0;
  bottom: 0;
  right: 36px;
  z-index: 3;
  display: flex;
  align-items: flex-end;
  justify-content: flex-end;
  pointer-events: auto;
}

.hero-ascii-pre {
  margin: 0;
  padding: 0;
  font-family: var(--font-mono);
  font-size: 7.9px;
  line-height: 1;
  letter-spacing: 0px;
  white-space: pre;
  color: var(--accent-blue);
  font-weight: 500;
  user-select: text;
  transform: translateY(2px);
}

.hero-ascii-loading {
  color: var(--accent-blue);
  font-size: 13px;
  padding-right: 48px;
}

/* Left Foreground Crimson Overprint Layer */
.hero-copy-layer {
  position: relative;
  z-index: 4;
  padding: 112px 0 0 36px;
  max-width: 760px;
  pointer-events: none;
}

.hero-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: 112px;
  font-weight: 800;
  line-height: 0.92;
  letter-spacing: -0.025em;
  color: var(--accent-red);
  text-transform: uppercase;
  /* Authentic Risograph overprint feel where crimson title crosses cobalt ASCII */
  mix-blend-mode: multiply;
  white-space: nowrap;
  pointer-events: auto;
}

.hero-subtitle {
  margin: 12px 0 0 2px;
  font-family: var(--font-display);
  font-size: 38px;
  font-weight: 700;
  line-height: 1.08;
  letter-spacing: 0.015em;
  color: var(--accent-red);
  text-transform: uppercase;
  mix-blend-mode: multiply;
  white-space: nowrap;
  pointer-events: auto;
}

.hero-description {
  margin: 28px 0 0 3px;
  max-width: 500px;
  font-family: var(--font-body);
  font-size: 21px;
  font-weight: 500;
  line-height: 1.78;
  letter-spacing: 0.08em;
  color: var(--accent-red);
  white-space: pre-line;
  pointer-events: auto;
}

.hero-meta {
  margin: 28px 0 0 3px;
  font-family: var(--font-mono);
  pointer-events: auto;
}

.hero-est {
  font-size: 13.5px;
  letter-spacing: 0.04em;
  color: var(--ink-primary);
  font-weight: 500;
}

.hero-tag-row {
  margin-top: 5px;
  display: flex;
  align-items: center;
  gap: 14px;
  font-size: 12.5px;
  letter-spacing: 0.04em;
}

.hero-tag {
  color: var(--accent-blue);
  font-weight: 600;
}

.hero-ascii-badge {
  color: var(--ink-primary);
  opacity: 0.72;
}
</style>
