<script setup lang="ts">
import SlashDivider from '../components/SlashDivider.vue'
</script>

<template>
  <div class="about-page">
    <header class="about-header">
      <div class="sub-eyebrow mono" data-morph>[ COLOPHON // DESIGN_SPEC ]</div>
      <h1 class="sub-title" data-morph>ABOUT THIS ARCHIVE</h1>
      <p class="sub-desc">
        Built around the principle of <strong>Expressive Shell, Restrained Reading</strong> —
        combining two-ink Risograph print discipline with modern Vue 3 + FastAPI engineering.
      </p>
      <SlashDivider />
    </header>

    <section class="spec-grid">
      <div class="spec-box" data-snap>
        <div class="spec-bar mono">
          <span data-morph>[ 01 // RISOGRAPH INK PALETTE ]</span>
          <span class="text-red">[•]</span>
        </div>
        <div class="spec-content">
          <div class="swatch-row mono">
            <span class="swatch" style="background: #F5F4EF"></span>
            <span>--bg-paper // #F5F4EF (Warm Uncoated Paper)</span>
          </div>
          <div class="swatch-row mono">
            <span class="swatch" style="background: #162032"></span>
            <span>--ink-primary // #162032 (Deep Reading Ink)</span>
          </div>
          <div class="swatch-row mono">
            <span class="swatch" style="background: #0B4F9C"></span>
            <span>--accent-blue // #0B4F9C (Cobalt Structure &amp; ASCII)</span>
          </div>
          <div class="swatch-row mono">
            <span class="swatch" style="background: #D62839"></span>
            <span>--accent-red // #D62839 (Crimson Overprint &amp; Active)</span>
          </div>
          <div class="swatch-row mono">
            <span class="swatch" style="background: #ECEAE2"></span>
            <span>--bg-subtle // #ECEAE2 (Code &amp; Quote Surface)</span>
          </div>
        </div>
      </div>

      <div class="spec-box" data-snap>
        <div class="spec-bar mono">
          <span data-morph>[ 02 // ARCHITECTURE STACK ]</span>
          <span class="text-red">[•]</span>
        </div>
        <div class="spec-content mono stack-list">
          <div>FRONTEND  :: Vue 3 + TypeScript + Vite + Markdown-It</div>
          <div>BACKEND   :: FastAPI + SQLite + Pydantic + RSS 2.0</div>
          <div>ASCII_GEN :: Python 3.12 + NumPy + Pillow (Sobel Edge-Aware)</div>
          <div>SOURCE    :: ascii-heroine.jpeg → scripts/output/ascii-heroine.txt</div>
          <div>RADIUS    :: 0px STRICT // NO SHADOWS // NO GRADIENTS</div>
        </div>
      </div>
    </section>

    <section class="manifesto-box" data-snap>
      <div class="spec-bar mono">
        <span data-morph>[ 03 // READING PHILOSOPHY ]</span>
        <span class="text-red">[•]</span>
      </div>
      <div class="manifesto-body">
        <p>
          The homepage hero is an indie zine cover: bitmapped 1-bit Bayer halftone corners, cobalt-blue
          portrait ASCII art generated directly from <code>ascii-heroine.jpeg</code>, and oversized
          crimson display typography colliding across the grid.
        </p>
        <p>
          The moment you click into an article, all visual noise steps aside. Body copy stays inside a
          disciplined <code>700px</code> measure with generous paper margins, sticky monospace section
          tracking, slash-bar dividers, titled <code>[ CODE_LOG ]</code> boxes, and cobalt-framed
          <strong>Archival Figure Boxes</strong> with warm paper matting padding.
        </p>
      </div>
    </section>
  </div>
</template>

<style scoped>
.about-page {
  max-width: 1040px;
  margin: 0 auto;
  padding: 36px 32px 72px;
}

.sub-eyebrow {
  font-size: 12.5px;
  color: var(--accent-red);
  letter-spacing: 0.04em;
  margin-bottom: 6px;
}

.sub-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: 42px;
  font-weight: 800;
  color: var(--accent-blue);
  letter-spacing: -0.02em;
  line-height: 1.05;
}

.sub-desc {
  margin: 12px 0 20px;
  font-size: 16.5px;
  line-height: 1.7;
  max-width: 720px;
}

.spec-grid {
  margin-top: 26px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.spec-box,
.manifesto-box {
  border: var(--border-ink);
  background: var(--bg-paper);
}

.manifesto-box {
  margin-top: 24px;
}

.spec-bar {
  display: flex;
  justify-content: space-between;
  padding: 8px 14px;
  border-bottom: var(--border-ink);
  background: var(--bg-subtle);
  font-size: 12.5px;
  font-weight: 700;
}

.spec-content {
  padding: 16px 18px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  font-size: 13px;
}

.swatch-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.swatch {
  display: inline-block;
  width: 22px;
  height: 22px;
  border: var(--border-ink);
  flex-shrink: 0;
}

.stack-list {
  line-height: 1.8;
}

.manifesto-body {
  padding: 18px 22px;
  font-size: 16px;
  line-height: 1.78;
}

.manifesto-body p {
  margin: 0 0 14px;
}

.manifesto-body p:last-child {
  margin-bottom: 0;
}

.manifesto-body code {
  font-family: var(--font-mono);
  font-size: 0.88em;
  background: var(--bg-subtle);
  color: var(--accent-blue);
  padding: 1px 5px;
  border: 1px solid var(--accent-blue);
}
</style>
