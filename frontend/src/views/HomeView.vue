<script setup lang="ts">
import { nextTick, onMounted, ref } from 'vue'
import HeroBanner from '../components/HeroBanner.vue'
import SlashDivider from '../components/SlashDivider.vue'
import ArticleRow from '../components/ArticleRow.vue'
import { api, type PostSummary, type SiteMetaResponse } from '../api/client'
import { decodeView } from '../utils/risoTransition'

const rootRef = ref<HTMLElement | null>(null)

const meta = ref<SiteMetaResponse>({
  brand: 'OTAKU ARCHIVE',
  hero_title: 'OTAKU LOG',
  hero_subtitle: 'PLAYLIST & DIGITAL ARCHIVE',
  hero_description: '自信人生二百年\n会当水击三千里',
  hero_est: '',
  hero_tag: '',
  article_count: 0,
  status: 'ONLINE',
})

const asciiArt = ref('')
const asciiMeta = ref('')
const articles = ref<PostSummary[]>([])
const page = ref(1)
const totalPages = ref(1)
const loading = ref(true)
const errorMsg = ref('')

async function loadArticles(targetPage: number) {
  loading.value = true
  try {
    const res = await api.listPosts({ page: targetPage, page_size: 6 })
    articles.value = res.items
    page.value = res.page
    totalPages.value = res.total_pages
    await nextTick()
    if (rootRef.value) {
      decodeView(rootRef.value, 220, true)
    }
  } catch (err) {
    errorMsg.value = err instanceof Error ? err.message : 'Failed to fetch articles'
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  const [metaRes, asciiRes] = await Promise.allSettled([
    api.getSiteMeta(),
    api.getHeroAscii(),
  ])

  if (metaRes.status === 'fulfilled') {
    meta.value = metaRes.value
  }
  if (asciiRes.status === 'fulfilled') {
    asciiArt.value = asciiRes.value.ascii_art
    asciiMeta.value = `[ ASCII: ${asciiRes.value.source_file} · ${asciiRes.value.cols}x${asciiRes.value.rows} ]`
  }

  await loadArticles(1)
})
</script>

<template>
  <div ref="rootRef" class="home-page">
    <HeroBanner
      :hero-title="meta.hero_title"
      :hero-subtitle="meta.hero_subtitle"
      :hero-description="meta.hero_description"
      :hero-est="meta.hero_est"
      :hero-tag="meta.hero_tag"
      :ascii-art="asciiArt"
      :ascii-meta="asciiMeta"
    />

    <section class="read-log-section" aria-label="近期文章">
      <div class="read-log-header">
        <div class="read-log-header-inner">
          <SlashDivider label="[ 近期文章 ]" />
        </div>
      </div>

      <div class="read-log-list">
        <div v-if="errorMsg" class="log-state error mono">
          [ 错误 // {{ errorMsg }} ]
        </div>
        <div v-else-if="loading && articles.length === 0" class="log-state mono">
          [ 正在加载阅读日志 // ... ]
        </div>
        <template v-else>
          <ArticleRow v-for="article in articles" :key="article.slug" :article="article" />
        </template>
      </div>

      <div class="read-log-pager">
        <div class="pager-left mono">
          <span class="pager-count">第 {{ page }} 页 / 共 {{ totalPages }} 页</span>

          <button
            v-if="page > 1"
            type="button"
            class="pager-action"
            @click="loadArticles(page - 1)"
          >
            ← 上一页
          </button>

          <button
            v-if="page < totalPages"
            type="button"
            class="pager-action"
            @click="loadArticles(page + 1)"
          >
            ⟶ 下一页
          </button>

          <RouterLink to="/articles" class="pager-link">[归档]</RouterLink>
        </div>

        <div class="pager-right mono">
          [ 共 {{ String(meta.article_count || articles.length).padStart(2, '0') }} 篇 ]
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.home-page {
  width: 100%;
}

.read-log-section {
  width: 100%;
  background-color: var(--bg-paper);
}

.read-log-header {
  width: 100%;
  border-bottom: var(--border-ink);
}

.read-log-header-inner {
  max-width: var(--page-max-width);
  margin: 0 auto;
  padding: 14px 32px;
}

.read-log-list {
  max-width: var(--page-max-width);
  margin: 0 auto;
}

.log-state {
  padding: 28px 32px;
  font-size: 14px;
  color: var(--accent-blue);
  border-bottom: var(--border-ink);
}

.log-state.error {
  color: var(--accent-red);
}

.read-log-pager {
  max-width: var(--page-max-width);
  margin: 0 auto;
  padding: 16px 32px 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 13.5px;
  letter-spacing: 0.03em;
}

.pager-left {
  display: flex;
  align-items: center;
  gap: 18px;
}

.pager-count {
  color: var(--ink-primary);
  font-weight: 600;
}

.pager-action,
.pager-link {
  border: none;
  background: transparent;
  padding: 0;
  font-family: var(--font-mono);
  font-size: 13.5px;
  color: var(--ink-primary);
  letter-spacing: 0.03em;
}

.pager-action:hover,
.pager-link:hover {
  color: var(--accent-red);
  text-decoration: underline;
  text-underline-offset: 4px;
}

.pager-right {
  color: var(--accent-blue);
  font-size: 12.5px;
}
</style>
