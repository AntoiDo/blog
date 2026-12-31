<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const props = defineProps<{
  status: string
  isTransitioning?: boolean
  transitionPulse?: number
}>()

const route = useRoute()

const isArticlesActive = computed(
  () => route.path === '/articles' || route.path.startsWith('/articles/')
)

const statusLabel = computed(() =>
  props.isTransitioning ? '[FETCHING_0x2A...]' : `[STATUS: ${props.status}]`
)
</script>

<template>
  <header class="site-header">
    <div class="header-inner">
      <RouterLink to="/" class="brand-link">
        <span class="brand-text">OTAKU ARCHIVE // LOG_v1.0</span>
        <span
          :key="transitionPulse"
          class="brand-dot"
          :class="{ 'riso-dot-flashing': isTransitioning }"
          aria-hidden="true"
        >
          [•]
        </span>
      </RouterLink>

      <nav class="main-nav" aria-label="Primary Navigation">
        <RouterLink to="/" class="nav-item" :class="{ active: route.path === '/' }">
          HOME
        </RouterLink>
        <span class="nav-sep" aria-hidden="true">•</span>

        <RouterLink to="/articles" class="nav-item" :class="{ active: isArticlesActive }">
          ARTICLES
        </RouterLink>
        <span class="nav-sep" aria-hidden="true">•</span>

        <RouterLink to="/playlists" class="nav-item" :class="{ active: route.path === '/playlists' }">
          PLAYLISTS
        </RouterLink>
        <span class="nav-sep" aria-hidden="true">•</span>

        <RouterLink to="/projects" class="nav-item" :class="{ active: route.path === '/projects' }">
          PROJECTS
        </RouterLink>
        <span class="nav-sep" aria-hidden="true">•</span>

        <RouterLink to="/about" class="nav-item" :class="{ active: route.path === '/about' }">
          ABOUT
        </RouterLink>
        <span class="nav-sep" aria-hidden="true">•</span>

        <a href="/api/rss.xml" target="_blank" rel="noopener" class="nav-item">
          RSS
        </a>
        <span class="nav-sep" aria-hidden="true">•</span>

        <span
          class="status-badge"
          :class="{ fetching: isTransitioning }"
          aria-live="polite"
        >
          {{ statusLabel }}
        </span>
      </nav>
    </div>
  </header>
</template>

<style scoped>
.site-header {
  position: sticky;
  top: 0;
  z-index: 60;
  width: 100%;
  height: var(--header-height);
  background-color: var(--bg-paper);
  border-bottom: var(--border-ink);
}

.header-inner {
  max-width: var(--page-max-width);
  height: 100%;
  margin: 0 auto;
  padding: 0 32px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-family: var(--font-mono);
}

.brand-link {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 0.03em;
  color: var(--ink-primary);
}

.brand-link:hover .brand-text {
  color: var(--accent-red);
}

.brand-dot {
  color: var(--accent-red);
  font-weight: 700;
  display: inline-block;
}

.main-nav {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 13.5px;
  letter-spacing: 0.04em;
}

.nav-item {
  color: var(--accent-blue);
  font-weight: 500;
  padding: 2px 0;
}

.nav-item:hover {
  color: var(--accent-red);
  text-decoration: underline;
  text-underline-offset: 5px;
  text-decoration-thickness: 1.5px;
}

.nav-item.active {
  color: var(--accent-blue);
  font-weight: 700;
  text-decoration: underline;
  text-underline-offset: 5px;
  text-decoration-thickness: 1.5px;
}

.nav-item.active:hover {
  color: var(--accent-red);
}

.nav-sep {
  color: var(--ink-primary);
  font-size: 10px;
  user-select: none;
}

.status-badge {
  color: var(--accent-red);
  font-weight: 600;
  letter-spacing: 0.03em;
  min-width: 158px;
  text-align: right;
  display: inline-block;
}

.status-badge.fetching {
  font-weight: 700;
}
</style>
