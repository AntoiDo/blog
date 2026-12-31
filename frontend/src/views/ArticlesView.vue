<script setup lang="ts">
import { nextTick, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import SlashDivider from '../components/SlashDivider.vue'
import ArticleRow from '../components/ArticleRow.vue'
import { api, type PostSummary } from '../api/client'
import { decodeView } from '../utils/risoTransition'

const rootRef = ref<HTMLElement | null>(null)

const route = useRoute()
const router = useRouter()

const articles = ref<PostSummary[]>([])
const allTags = ref<string[]>([])
const allCategories = ref<string[]>([])
const activeTag = ref('')
const activeCategory = ref('')
const searchQuery = ref('')
const page = ref(1)
const total = ref(0)
const totalPages = ref(1)
const loading = ref(true)

async function fetchList(targetPage = 1) {
  loading.value = true
  try {
    const res = await api.listPosts({
      page: targetPage,
      page_size: 12,
      tag: activeTag.value || undefined,
      category: activeCategory.value || undefined,
      q: searchQuery.value.trim() || undefined,
    })
    articles.value = res.items
    allTags.value = res.all_tags
    allCategories.value = res.all_categories
    page.value = res.page
    total.value = res.total
    totalPages.value = res.total_pages
    await nextTick()
    if (rootRef.value) {
      decodeView(rootRef.value, 220, true)
    }
  } finally {
    loading.value = false
  }
}

function selectTag(tag: string) {
  activeTag.value = activeTag.value === tag ? '' : tag
  router.replace({ query: activeTag.value ? { tag: activeTag.value } : {} })
  fetchList(1)
}

function selectCategory(cat: string) {
  activeCategory.value = activeCategory.value === cat ? '' : cat
  fetchList(1)
}

function clearFilters() {
  activeTag.value = ''
  activeCategory.value = ''
  searchQuery.value = ''
  router.replace({ query: {} })
  fetchList(1)
}

watch(
  () => route.query.tag,
  (tag) => {
    activeTag.value = typeof tag === 'string' ? tag.toUpperCase() : ''
    fetchList(1)
  }
)

onMounted(() => {
  if (typeof route.query.tag === 'string') {
    activeTag.value = route.query.tag.toUpperCase()
  }
  fetchList(1)
})
</script>

<template>
  <div ref="rootRef" class="archive-page">
    <section class="archive-header">
      <div class="archive-header-top">
        <div>
          <div class="archive-eyebrow mono" data-morph>[ FULL DIRECTORY // READ_LOG ]</div>
          <h1 class="archive-title" data-morph>ARTICLES ARCHIVE</h1>
        </div>
      </div>

      <SlashDivider />

      <!-- Filter Bar -->
      <div class="filter-bar mono" data-snap>
        <div class="filter-group">
          <span class="filter-label">SEARCH:</span>
          <input
            v-model="searchQuery"
            type="text"
            class="search-input"
            placeholder="keyword / title / tag..."
            @keyup.enter="fetchList(1)"
          />
          <button type="button" class="filter-btn" @click="fetchList(1)">FIND</button>
          <button
            v-if="activeTag || activeCategory || searchQuery"
            type="button"
            class="filter-btn clear-btn"
            @click="clearFilters"
          >
            [RESET]
          </button>
        </div>

        <div class="filter-stats">
          MATCHING: {{ String(total).padStart(2, '0') }} ENTRIES
        </div>
      </div>

      <div class="chip-rows mono" data-snap>
        <div v-if="allCategories.length > 0" class="chip-row">
          <span class="filter-label">CAT:</span>
          <button
            v-for="cat in allCategories"
            :key="cat"
            type="button"
            class="chip-btn"
            :class="{ active: activeCategory === cat }"
            @click="selectCategory(cat)"
          >
            {{ cat }}
          </button>
        </div>
        <div v-if="allTags.length > 0" class="chip-row">
          <span class="filter-label">TAG:</span>
          <button
            v-for="tag in allTags"
            :key="tag"
            type="button"
            class="chip-btn"
            :class="{ active: activeTag === tag }"
            @click="selectTag(tag)"
          >
            [{{ tag }}]
          </button>
        </div>
      </div>
    </section>

    <section class="archive-list">
      <div v-if="loading" class="list-empty mono">[ QUERYING ARCHIVE // ... ]</div>
      <div v-else-if="articles.length === 0" class="list-empty mono">
        [ 0 MATCHES FOUND — TRY CLEARING ACTIVE FILTERS ]
      </div>
      <template v-else>
        <ArticleRow v-for="art in articles" :key="art.slug" :article="art" />
      </template>

      <div v-if="totalPages > 1" class="archive-pager mono">
        <span>PAGE {{ page }} OF {{ totalPages }}</span>
        <div class="pager-controls">
          <button v-if="page > 1" type="button" class="filter-btn" @click="fetchList(page - 1)">
            ← PREV
          </button>
          <button
            v-if="page < totalPages"
            type="button"
            class="filter-btn"
            @click="fetchList(page + 1)"
          >
            NEXT →
          </button>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.archive-page {
  max-width: var(--page-max-width);
  margin: 0 auto;
}

.archive-header {
  padding: 32px 32px 20px;
  border-bottom: var(--border-ink);
}

.archive-header-top {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  margin-bottom: 16px;
}

.archive-eyebrow {
  font-size: 12.5px;
  color: var(--accent-red);
  letter-spacing: 0.04em;
  margin-bottom: 6px;
}

.archive-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: 42px;
  font-weight: 800;
  color: var(--accent-blue);
  letter-spacing: -0.02em;
  line-height: 1;
}

.filter-bar {
  margin-top: 18px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  font-size: 13px;
}

.filter-group {
  display: flex;
  align-items: center;
  gap: 10px;
}

.filter-label {
  color: var(--accent-blue);
  font-weight: 700;
  font-size: 12.5px;
}

.search-input {
  width: 300px;
  padding: 6px 10px;
  font-size: 13px;
  border: var(--border-ink);
  background: var(--bg-paper);
}

.filter-btn {
  padding: 6px 12px;
  font-size: 12.5px;
  font-weight: 600;
  color: var(--accent-blue);
  border: var(--border-ink);
  background: var(--bg-paper);
}

.filter-btn:hover {
  color: var(--bg-paper);
  background: var(--accent-red);
  border-color: var(--accent-red);
}

.clear-btn {
  color: var(--accent-red);
  border-color: var(--accent-red);
}

.filter-stats {
  font-size: 12.5px;
  color: var(--ink-primary);
}

.chip-rows {
  margin-top: 14px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.chip-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.chip-btn {
  padding: 3px 9px;
  font-size: 12px;
  border: 1px solid var(--accent-blue);
  color: var(--ink-primary);
  background: var(--bg-paper);
}

.chip-btn:hover {
  color: var(--accent-red);
  border-color: var(--accent-red);
}

.chip-btn.active {
  background: var(--accent-red);
  color: var(--bg-paper);
  border-color: var(--accent-red);
}

.list-empty {
  padding: 36px 32px;
  color: var(--accent-blue);
  border-bottom: var(--border-ink);
  font-size: 14px;
}

.archive-pager {
  padding: 18px 32px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 13px;
}

.pager-controls {
  display: flex;
  gap: 10px;
}
</style>
