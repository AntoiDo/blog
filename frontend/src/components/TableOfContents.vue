<script setup lang="ts">
import type { TocItem } from '../utils/markdown'

defineProps<{
  items: TocItem[]
  activeId: string
}>()

function scrollToSection(id: string) {
  const el = document.getElementById(id)
  if (el) {
    el.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
}
</script>

<template>
  <aside v-if="items.length > 0" class="toc-box" data-snap aria-label="Table of Contents">
    <div class="toc-title" data-morph>[ TABLE OF CONTENTS ]</div>
    <ul class="toc-list">
      <li
        v-for="item in items"
        :key="item.id"
        class="toc-item"
        :class="{ active: item.id === activeId, sub: item.level === 3 }"
      >
        <button type="button" class="toc-btn" @click="scrollToSection(item.id)">
          <span class="toc-prefix" aria-hidden="true">
            {{ item.id === activeId ? '>>>' : '' }}
          </span>
          <span class="toc-label" data-morph>{{ item.text }}</span>
        </button>
      </li>
    </ul>
  </aside>
</template>

<style scoped>
.toc-box {
  position: sticky;
  top: 84px;
  width: var(--toc-width);
  border: var(--border-ink);
  background-color: var(--bg-paper);
  padding: 16px 16px 18px 16px;
}

.toc-title {
  font-family: var(--font-mono);
  font-size: 13px;
  font-weight: 700;
  color: var(--ink-primary);
  letter-spacing: 0.04em;
  margin-bottom: 14px;
}

.toc-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.toc-item.sub {
  padding-left: 14px;
}

.toc-btn {
  display: grid;
  grid-template-columns: 30px minmax(0, 1fr);
  align-items: baseline;
  width: 100%;
  text-align: left;
  border: none;
  background: transparent;
  padding: 2px 0;
  font-family: var(--font-mono);
  font-size: 12.5px;
  line-height: 1.5;
  color: var(--ink-primary);
}

.toc-prefix {
  color: var(--accent-red);
  font-weight: 700;
  letter-spacing: -0.04em;
}

.toc-item.active .toc-btn {
  color: var(--accent-red);
  font-weight: 700;
}

.toc-btn:hover {
  color: var(--accent-red);
}
</style>
