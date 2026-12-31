<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import TableOfContents from '../components/TableOfContents.vue'
import SlashDivider from '../components/SlashDivider.vue'
import { api, type ArticleDetail } from '../api/client'
import { renderArticleMarkdown, type TocItem } from '../utils/markdown'
import { decodeView } from '../utils/risoTransition'

const route = useRoute()
const router = useRouter()
const rootRef = ref<HTMLElement | null>(null)

const article = ref<ArticleDetail | null>(null)
const loading = ref(true)
const errorMsg = ref('')
const activeTocId = ref('')
const bookmarked = ref(false)
const shareCopied = ref(false)
const proseRef = ref<HTMLElement | null>(null)

const rendered = computed(() => {
  if (!article.value) return { html: '', toc: [] as TocItem[] }
  return renderArticleMarkdown(article.value.content_md)
})

function loadBookmarkState(slug: string) {
  try {
    const saved = JSON.parse(localStorage.getItem('otaku_bookmarks') || '[]') as string[]
    bookmarked.value = saved.includes(slug)
  } catch {
    bookmarked.value = false
  }
}

function toggleBookmark() {
  if (!article.value) return
  const slug = article.value.slug
  try {
    const saved = new Set<string>(JSON.parse(localStorage.getItem('otaku_bookmarks') || '[]'))
    if (saved.has(slug)) {
      saved.delete(slug)
      bookmarked.value = false
    } else {
      saved.add(slug)
      bookmarked.value = true
    }
    localStorage.setItem('otaku_bookmarks', JSON.stringify(Array.from(saved)))
  } catch {
    bookmarked.value = !bookmarked.value
  }
}

async function copyShareLink() {
  try {
    await navigator.clipboard.writeText(window.location.href)
    shareCopied.value = true
    setTimeout(() => {
      shareCopied.value = false
    }, 1800)
  } catch {
    shareCopied.value = false
  }
}

function handleProseClick(ev: MouseEvent) {
  const target = ev.target as HTMLElement | null
  if (!target) return
  const btn = target.closest('.code-copy-btn') as HTMLButtonElement | null
  if (!btn) return
  const raw = btn.dataset.copyCode
  if (!raw) return
  const decoded = decodeURIComponent(raw)
  navigator.clipboard?.writeText(decoded).then(() => {
    btn.textContent = 'COPIED'
    setTimeout(() => {
      btn.textContent = 'COPY'
    }, 1500)
  })
}

function updateActiveHeadingOnScroll() {
  const toc = rendered.value.toc
  if (toc.length === 0) return

  const threshold = 130
  let current = toc[0].id
  for (const item of toc) {
    const el = document.getElementById(item.id)
    if (!el) continue
    const top = el.getBoundingClientRect().top
    if (top <= threshold) {
      current = item.id
    } else {
      break
    }
  }
  activeTocId.value = current
}

async function fetchArticle(slug: string) {
  loading.value = true
  errorMsg.value = ''
  try {
    const data = await api.getArticle(slug)
    article.value = data
    document.title = `${data.title} — OTAKU ARCHIVE`
    loadBookmarkState(slug)
    await nextTick()
    if (rendered.value.toc.length > 0) {
      activeTocId.value = rendered.value.toc[0].id
    } else {
      activeTocId.value = ''
    }
    updateActiveHeadingOnScroll()
    if (rootRef.value) {
      decodeView(rootRef.value, 220, true)
    }
  } catch (err) {
    article.value = null
    errorMsg.value = err instanceof Error ? err.message : 'Article not found'
  } finally {
    loading.value = false
  }
}

function filterByTag(tag: string) {
  router.push({ path: '/articles', query: { tag } })
}

watch(
  () => route.params.slug,
  (newSlug) => {
    if (typeof newSlug === 'string' && newSlug) {
      fetchArticle(newSlug)
    }
  }
)

onMounted(() => {
  window.addEventListener('scroll', updateActiveHeadingOnScroll, { passive: true })
  const slug = route.params.slug
  if (typeof slug === 'string' && slug) {
    fetchArticle(slug)
  }
})

onBeforeUnmount(() => {
  window.removeEventListener('scroll', updateActiveHeadingOnScroll)
  document.title = 'OTAKU ARCHIVE // LOG_v1.0'
})
</script>

<template>
  <div ref="rootRef" class="detail-page">
    <div v-if="loading" class="detail-status mono">[ LOADING ARTICLE // ... ]</div>
    <div v-else-if="errorMsg || !article" class="detail-status error mono">
      <div>[ 404 // {{ errorMsg || 'ENTRY NOT FOUND' }} ]</div>
      <RouterLink to="/articles" class="back-link">← BACK TO ARTICLES</RouterLink>
    </div>

    <div v-else class="detail-layout">
      <!-- Main Restrained Reading Column (strictly 700px wide) -->
      <article class="reading-column">
        <RouterLink to="/articles" class="back-link mono" data-morph>
          ← BACK TO ARTICLES // READ_LOG [{{ article.hex_code }}]
        </RouterLink>

        <header class="article-header">
          <div class="meta-bar mono">
            <div class="meta-left" data-morph>
              {{ article.published_at }} // {{ article.category }} // {{ article.reading_time_min }} MIN READ
            </div>
            <div class="meta-tags">
              <button
                v-for="tag in article.tags"
                :key="tag"
                type="button"
                class="meta-tag-btn"
                data-morph
                @click="filterByTag(tag)"
              >
                [{{ tag }}]
              </button>
            </div>
          </div>

          <h1 class="article-title" data-morph>{{ article.title }}</h1>
          <p v-if="article.subtitle" class="article-lead" data-morph>{{ article.subtitle }}</p>
        </header>

        <div class="header-divider">
          <SlashDivider />
        </div>

        <!-- Iron Rule: NEVER apply character morph/scramble inside .article-prose -->
        <div
          ref="proseRef"
          class="article-prose"
          data-snap
          v-html="rendered.html"
          @click="handleProseClick"
        />

        <div class="bottom-divider">
          <SlashDivider />
        </div>

        <footer class="article-footer mono">
          <div class="article-nav">
            <RouterLink
              v-if="article.next_article"
              :to="`/articles/${article.next_article.slug}`"
              class="nav-continue"
            >
              CONTINUE READING: {{ article.next_article.title }} →
            </RouterLink>
            <RouterLink
              v-else-if="article.prev_article"
              :to="`/articles/${article.prev_article.slug}`"
              class="nav-continue"
            >
              ← PREVIOUS ENTRY: {{ article.prev_article.title }}
            </RouterLink>
            <RouterLink v-else to="/articles" class="nav-continue">
              ← RETURN TO FULL ARCHIVE
            </RouterLink>
          </div>

          <div class="article-actions">
            <button type="button" class="action-btn" @click="copyShareLink">
              [{{ shareCopied ? 'COPIED' : 'SHARE' }}]
            </button>
            <button
              type="button"
              class="action-btn"
              :class="{ active: bookmarked }"
              @click="toggleBookmark"
            >
              [{{ bookmarked ? 'BOOKMARKED' : 'BOOKMARK' }}]
            </button>
            <a href="/api/rss.xml" target="_blank" rel="noopener" class="action-btn">
              [RSS FEED]
            </a>
          </div>
        </footer>
      </article>

      <!-- Right Sticky Monospace Table of Contents -->
      <div class="toc-column">
        <TableOfContents :items="rendered.toc" :active-id="activeTocId" />
      </div>
    </div>
  </div>
</template>

<style scoped>
.detail-page {
  width: 100%;
  background-color: var(--bg-paper);
}

.detail-status {
  max-width: 1040px;
  margin: 0 auto;
  padding: 64px 32px;
  font-size: 14px;
  color: var(--accent-blue);
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.detail-status.error {
  color: var(--accent-red);
}

.detail-layout {
  max-width: 1100px;
  margin: 0 auto;
  padding: 36px 32px 72px;
  display: grid;
  grid-template-columns: var(--reading-width) var(--toc-width);
  justify-content: space-between;
  align-items: stretch;
  gap: 44px;
}

.reading-column {
  width: var(--reading-width);
  min-width: 0;
}

.back-link {
  display: inline-block;
  font-size: 12.5px;
  letter-spacing: 0.04em;
  color: var(--accent-blue);
  margin-bottom: 18px;
}

.back-link:hover {
  color: var(--accent-red);
  text-decoration: underline;
  text-underline-offset: 4px;
}

.meta-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  font-size: 12.5px;
  letter-spacing: 0.03em;
  color: var(--ink-primary);
  margin-bottom: 12px;
}

.meta-tags {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  justify-content: flex-end;
}

.meta-tag-btn {
  border: none;
  background: transparent;
  padding: 0;
  font-family: var(--font-mono);
  font-size: 12.5px;
  color: var(--accent-red);
  letter-spacing: 0.03em;
}

.meta-tag-btn:hover {
  text-decoration: underline;
  text-underline-offset: 3px;
}

.article-title {
  margin: 0;
  font-family: var(--font-body);
  font-size: 27px;
  font-weight: 700;
  line-height: 1.35;
  color: var(--accent-blue);
  letter-spacing: -0.01em;
}

.article-lead {
  margin: 12px 0 0 0;
  font-family: var(--font-body);
  font-size: 16px;
  line-height: 1.65;
  color: var(--ink-primary);
}

.header-divider {
  margin: 20px 0 26px;
}

.bottom-divider {
  margin: 34px 0 18px;
}

.article-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  font-size: 12.5px;
  letter-spacing: 0.03em;
}

.article-nav {
  min-width: 0;
  flex: 1;
}

.nav-continue {
  color: var(--ink-primary);
  font-weight: 600;
  display: inline-block;
  max-width: 100%;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.nav-continue:hover {
  color: var(--accent-red);
  text-decoration: underline;
  text-underline-offset: 4px;
}

.article-actions {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-shrink: 0;
}

.action-btn {
  border: none;
  background: transparent;
  padding: 0;
  font-family: var(--font-mono);
  font-size: 12.5px;
  color: var(--ink-primary);
  letter-spacing: 0.03em;
}

.action-btn:hover,
.action-btn.active {
  color: var(--accent-red);
}

.toc-column {
  width: var(--toc-width);
  align-self: stretch;
}
</style>
