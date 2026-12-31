<script setup lang="ts">
import { computed, nextTick, onMounted, ref } from 'vue'
import SlashDivider from '../components/SlashDivider.vue'
import { api, formatDateDot, type PostDetail } from '../api/client'
import { renderArticleMarkdown } from '../utils/markdown'
import { decodeView } from '../utils/risoTransition'

const rootRef = ref<HTMLElement | null>(null)
const about = ref<PostDetail | null>(null)
const loading = ref(true)
const errorMsg = ref('')

const rendered = computed(() => {
  if (!about.value) return { html: '', toc: [] }
  return renderArticleMarkdown(about.value.content_md)
})

onMounted(async () => {
  try {
    about.value = await api.getAbout()
    await nextTick()
    if (rootRef.value) {
      decodeView(rootRef.value, 220, true)
    }
  } catch (err) {
    errorMsg.value = err instanceof Error ? err.message : 'Failed to load About page'
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div ref="rootRef" class="about-page">
    <header class="about-header">
      <div class="sub-eyebrow mono" data-morph>
        [ COLOPHON // UPDATED: {{ about ? formatDateDot(about.updated_at) : '----.--.--' }} ]
      </div>
      <h1 class="sub-title" data-morph>{{ about?.title || 'ABOUT THIS ARCHIVE' }}</h1>
      <p v-if="about?.summary" class="sub-desc" data-morph>{{ about.summary }}</p>
      <SlashDivider />
    </header>

    <div v-if="loading" class="state-msg mono">[ LOADING COLOPHON // ... ]</div>
    <div v-else-if="errorMsg" class="state-msg error mono">[ ERROR // {{ errorMsg }} ]</div>

    <section v-else class="about-body-box" data-snap>
      <div class="spec-bar mono">
        <span data-morph>[ MARKDOWN_SOURCE // ABOUT.MD ]</span>
        <span class="text-red">[•]</span>
      </div>
      <div class="about-prose-wrap">
        <div class="article-prose" v-html="rendered.html" />
      </div>
    </section>
  </div>
</template>

<style scoped>
.about-page {
  max-width: 820px;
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

.state-msg {
  padding: 28px 0;
  color: var(--accent-blue);
  font-size: 14px;
}

.state-msg.error {
  color: var(--accent-red);
}

.about-body-box {
  margin-top: 24px;
  border: var(--border-ink);
  background: var(--bg-paper);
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

.about-prose-wrap {
  padding: 24px 28px;
}
</style>
