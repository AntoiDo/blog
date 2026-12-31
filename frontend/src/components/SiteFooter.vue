<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  visitors: number
}>()

const paddedVisitors = computed(() => String(props.visitors).padStart(7, '0'))

function scrollToTop() {
  window.scrollTo({ top: 0, behavior: 'smooth' })
}
</script>

<template>
  <footer class="site-footer">
    <div class="footer-inner">
      <div class="footer-left">
        © 2026 OTAKU LOG. ALL TEXT STANDARDS OBSERVED. [VISITORS: {{ paddedVisitors }}]
      </div>
      <div class="footer-right">
        <RouterLink to="/articles" class="footer-link">// READ_LOG</RouterLink>
        <button type="button" class="footer-btn" @click="scrollToTop">
          // BACK TO TOP ↑
        </button>
      </div>
    </div>
  </footer>
</template>

<style scoped>
.site-footer {
  width: 100%;
  border-top: var(--border-ink);
  background-color: var(--bg-paper);
  margin-top: auto;
}

.footer-inner {
  max-width: var(--page-max-width);
  margin: 0 auto;
  padding: 14px 32px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-family: var(--font-mono);
  font-size: 12.5px;
  letter-spacing: 0.03em;
  color: var(--ink-primary);
}

.footer-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.footer-link,
.footer-btn {
  font-family: var(--font-mono);
  font-size: 12.5px;
  color: var(--ink-primary);
  border: none;
  background: transparent;
  padding: 0;
  letter-spacing: 0.03em;
}

.footer-link:hover,
.footer-btn:hover {
  color: var(--accent-red);
  text-decoration: underline;
  text-underline-offset: 4px;
}
</style>
