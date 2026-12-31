<script setup lang="ts">
defineProps<{
  label?: string
}>()

const slashes = '/'.repeat(220)
</script>

<template>
  <div class="slash-bar">
    <span v-if="label" class="slash-label" data-morph>{{ label }}</span>
    <span class="slash-fill" data-snap aria-hidden="true">{{ slashes }}</span>
  </div>
</template>

<style scoped>
.slash-bar {
  display: flex;
  align-items: center;
  gap: 14px;
  width: 100%;
  overflow: hidden;
  font-family: var(--font-mono);
  user-select: none;
}

.slash-label {
  flex-shrink: 0;
  font-size: 14px;
  font-weight: 600;
  color: var(--ink-primary);
  letter-spacing: 0.03em;
}

.slash-fill {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  white-space: nowrap;
  font-size: 14px;
  color: var(--accent-blue);
  letter-spacing: 0.08em;
}
</style>
