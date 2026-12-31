<script setup lang="ts">
import { formatDateDot, type PostSummary } from '../api/client'

defineProps<{
  article: PostSummary
}>()

function formatMin(minutes: number): string {
  return `${String(minutes).padStart(2, '0')} 分钟`
}
</script>

<template>
  <RouterLink :to="`/articles/${article.slug}`" class="article-row">
    <span class="row-arrow" aria-hidden="true">&gt;&gt;&gt;</span>
    <span class="row-date" data-morph>{{ formatDateDot(article.created_at) }}</span>
    <span class="row-title" data-morph>{{ article.title }}</span>
    <span class="row-tags">
      <span v-for="tag in article.tags" :key="tag" class="row-tag" data-morph>[{{ tag }}]</span>
    </span>
    <span class="row-min" data-morph>{{ formatMin(article.reading_time) }}</span>
  </RouterLink>
</template>

<style scoped>
.article-row {
  display: grid;
  grid-template-columns: 44px 128px minmax(0, 1fr) auto 86px;
  align-items: center;
  gap: 12px;
  padding: 15px 32px;
  border-bottom: var(--border-ink);
  color: var(--ink-primary);
  background-color: var(--bg-paper);
  text-decoration: none;
}

.row-arrow {
  font-family: var(--font-mono);
  font-size: 15px;
  font-weight: 700;
  color: var(--accent-red);
  opacity: 0;
  letter-spacing: -0.02em;
  user-select: none;
}

.row-date {
  font-family: var(--font-mono);
  font-size: 15px;
  letter-spacing: 0.02em;
  color: inherit;
}

.row-title {
  font-family: var(--font-body);
  font-size: 17px;
  font-weight: 500;
  color: inherit;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.row-tags {
  display: inline-flex;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
  font-family: var(--font-mono);
  font-size: 13.5px;
  letter-spacing: 0.03em;
  color: inherit;
  white-space: nowrap;
}

.row-min {
  font-family: var(--font-mono);
  font-size: 13.5px;
  letter-spacing: 0.03em;
  text-align: right;
  color: inherit;
  white-space: nowrap;
}

/* Crisp Risograph Crimson Hover State */
.article-row:hover {
  color: var(--accent-red);
}

.article-row:hover .row-arrow {
  opacity: 1;
}
</style>
