<script setup lang="ts">
import { onMounted, ref } from 'vue'
import SiteHeader from './components/SiteHeader.vue'
import SiteFooter from './components/SiteFooter.vue'
import { api } from './api/client'
import {
  collapseView,
  decodeView,
  finishTransition,
  isTransitioning,
  transitionPulse,
} from './utils/risoTransition'

const siteStatus = ref('ONLINE')
const visitors = ref(48296)

function waitMs(ms: number): Promise<void> {
  return new Promise((resolve) => window.setTimeout(resolve, ms))
}

async function onLeave(el: Element, done: () => void) {
  await collapseView(el as HTMLElement, 120)
  done()
}

async function onEnter(el: Element, done: () => void) {
  await Promise.all([decodeView(el as HTMLElement, 220, false), waitMs(220)])
  finishTransition()
  done()
}

onMounted(async () => {
  try {
    const meta = await api.getSiteMeta(true)
    visitors.value = meta.visitors
    siteStatus.value = meta.status
  } catch {
    siteStatus.value = 'OFFLINE'
  }
})
</script>

<template>
  <div class="app-shell">
    <SiteHeader
      :status="siteStatus"
      :is-transitioning="isTransitioning"
      :transition-pulse="transitionPulse"
    />
    <main class="app-main">
      <RouterView v-slot="{ Component, route }">
        <Transition
          mode="out-in"
          :css="false"
          @leave="onLeave"
          @enter="onEnter"
        >
          <component :is="Component" :key="route.fullPath" />
        </Transition>
      </RouterView>
    </main>
    <SiteFooter :visitors="visitors" />
  </div>
</template>

<style scoped>
.app-shell {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: var(--bg-paper);
}

.app-main {
  flex: 1;
}
</style>
