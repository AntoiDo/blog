<script setup lang="ts">
import { nextTick, onMounted, ref } from 'vue'
import SlashDivider from '../components/SlashDivider.vue'
import { api, type LinkGroup } from '../api/client'
import { decodeView } from '../utils/risoTransition'

const rootRef = ref<HTMLElement | null>(null)
const groups = ref<LinkGroup[]>([])
const loading = ref(true)
const errorMsg = ref('')

onMounted(async () => {
  try {
    const res = await api.listLinks()
    groups.value = res.groups
    await nextTick()
    if (rootRef.value) {
      decodeView(rootRef.value, 220, true)
    }
  } catch (err) {
    errorMsg.value = err instanceof Error ? err.message : 'Failed to fetch links'
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div ref="rootRef" class="sub-page">
    <header class="sub-header">
      <div class="sub-eyebrow mono" data-morph>[ INDEX // FRIENDS &amp; EXTERNAL ARCHIVES ]</div>
      <h1 class="sub-title" data-morph>LINKS DIRECTORY</h1>
      <p class="sub-desc" data-morph>
        Independent blogs, print references, and tools bookmarked along the way.
      </p>
      <SlashDivider />
    </header>

    <div v-if="loading" class="state-msg mono">[ LOADING LINKS_INDEX // ... ]</div>
    <div v-else-if="errorMsg" class="state-msg error mono">[ ERROR // {{ errorMsg }} ]</div>
    <div v-else-if="groups.length === 0" class="state-msg mono">[ 0 LINKS RECORDED ]</div>

    <div v-else class="group-stack">
      <section v-for="group in groups" :key="group.category" class="link-group-box" data-snap>
        <div class="group-bar mono">
          <span data-morph>[ CATEGORY // {{ group.category }} ]</span>
          <span class="text-red">[{{ String(group.items.length).padStart(2, '0') }}]</span>
        </div>

        <div class="link-list">
          <a
            v-for="item in group.items"
            :key="item.id"
            :href="item.url"
            target="_blank"
            rel="noopener noreferrer"
            class="link-row"
          >
            <span class="row-arrow mono" aria-hidden="true">&gt;&gt;&gt;</span>
            <span class="row-main">
              <span class="row-name" data-morph>{{ item.name }}</span>
              <span v-if="item.description" class="row-desc">{{ item.description }}</span>
            </span>
            <span class="row-url mono">{{ item.url.replace(/^https?:\/\//, '') }} ↗</span>
          </a>
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
.sub-page {
  max-width: 1120px;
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
  margin: 10px 0 18px;
  color: var(--ink-primary);
  font-size: 16px;
}

.state-msg {
  padding: 28px 0;
  color: var(--accent-blue);
}

.state-msg.error {
  color: var(--accent-red);
}

.group-stack {
  margin-top: 26px;
  display: flex;
  flex-direction: column;
  gap: 26px;
}

.link-group-box {
  border: var(--border-ink);
  background: var(--bg-paper);
}

.group-bar {
  display: flex;
  justify-content: space-between;
  padding: 8px 16px;
  border-bottom: var(--border-ink);
  background: var(--bg-subtle);
  font-size: 12.5px;
  font-weight: 700;
}

.link-row {
  display: grid;
  grid-template-columns: 40px minmax(0, 1fr) auto;
  align-items: center;
  gap: 14px;
  padding: 14px 18px;
  border-bottom: 1px solid var(--bg-subtle);
  color: var(--ink-primary);
}

.link-row:last-child {
  border-bottom: none;
}

.row-arrow {
  color: var(--accent-red);
  font-weight: 700;
  opacity: 0;
}

.row-main {
  display: flex;
  flex-direction: column;
  gap: 3px;
  min-width: 0;
}

.row-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--accent-blue);
}

.row-desc {
  font-size: 13.5px;
  color: var(--ink-primary);
}

.row-url {
  font-size: 12px;
  color: var(--accent-blue);
  white-space: nowrap;
}

.link-row:hover .row-arrow {
  opacity: 1;
}

.link-row:hover .row-name,
.link-row:hover .row-url {
  color: var(--accent-red);
}
</style>
