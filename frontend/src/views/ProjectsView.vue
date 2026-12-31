<script setup lang="ts">
import { nextTick, onMounted, ref } from 'vue'
import SlashDivider from '../components/SlashDivider.vue'
import { api, type ProjectItem } from '../api/client'
import { decodeView } from '../utils/risoTransition'

const rootRef = ref<HTMLElement | null>(null)
const projects = ref<ProjectItem[]>([])
const loading = ref(true)

onMounted(async () => {
  try {
    projects.value = await api.listProjects()
    await nextTick()
    if (rootRef.value) {
      decodeView(rootRef.value, 220, true)
    }
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div ref="rootRef" class="sub-page">
    <header class="sub-header">
      <div class="sub-eyebrow mono" data-morph>[ LAB_INDEX // SOFTWARE EXPERIMENTS ]</div>
      <h1 class="sub-title" data-morph>PROJECTS</h1>
      <p class="sub-desc" data-morph>
        Small single-purpose tools for ASCII typography, 1-bit dithering, and indie web publishing.
      </p>
      <SlashDivider />
    </header>

    <div v-if="loading" class="state-msg mono">[ LOADING LAB_INDEX // ... ]</div>

    <div v-else class="project-grid">
      <article v-for="prj in projects" :key="prj.code" class="project-card" data-snap>
        <div class="project-top mono">
          <span data-morph>[ {{ prj.code }} // {{ prj.year }} ]</span>
          <span class="text-red" data-morph>[{{ prj.status }}]</span>
        </div>

        <div class="project-body">
          <h2 class="project-name" data-morph>{{ prj.name }}</h2>
          <p class="project-summary">{{ prj.summary }}</p>

          <ul class="project-highlights">
            <li v-for="h in prj.highlights" :key="h">{{ h }}</li>
          </ul>

          <div class="project-stack mono">
            <span v-for="tech in prj.stack" :key="tech" class="stack-pill">[{{ tech }}]</span>
          </div>
        </div>

        <div class="project-footer mono">
          <RouterLink :to="prj.repo_url" class="project-link">
            &gt;&gt;&gt; READ TECHNICAL WRITEUP →
          </RouterLink>
        </div>
      </article>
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
  font-size: 16px;
  color: var(--ink-primary);
}

.state-msg {
  padding: 28px 0;
  color: var(--accent-blue);
}

.project-grid {
  margin-top: 26px;
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 24px;
}

.project-card {
  display: flex;
  flex-direction: column;
  border: var(--border-ink);
  background: var(--bg-paper);
}

.project-top {
  display: flex;
  justify-content: space-between;
  padding: 8px 14px;
  border-bottom: var(--border-ink);
  background: var(--bg-subtle);
  font-size: 12px;
  font-weight: 600;
}

.project-body {
  padding: 18px 18px 16px;
  flex: 1;
}

.project-name {
  margin: 0 0 10px;
  font-family: var(--font-mono);
  font-size: 16px;
  color: var(--accent-blue);
  line-height: 1.35;
}

.project-summary {
  margin: 0 0 14px;
  font-size: 14.5px;
  line-height: 1.65;
  color: var(--ink-primary);
}

.project-highlights {
  margin: 0 0 16px;
  padding-left: 18px;
  font-size: 13.5px;
  line-height: 1.6;
}

.project-highlights li::marker {
  color: var(--accent-red);
}

.project-stack {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  font-size: 11.5px;
  color: var(--accent-blue);
}

.project-footer {
  padding: 10px 16px;
  border-top: var(--border-ink);
  font-size: 12.5px;
  font-weight: 600;
}

.project-link {
  color: var(--ink-primary);
}

.project-link:hover {
  color: var(--accent-red);
}
</style>
