<script setup lang="ts">
import { nextTick, onMounted, ref } from 'vue'
import SlashDivider from '../components/SlashDivider.vue'
import { api, type PlaylistItem } from '../api/client'
import { decodeView } from '../utils/risoTransition'

const rootRef = ref<HTMLElement | null>(null)
const playlists = ref<PlaylistItem[]>([])
const loading = ref(true)

onMounted(async () => {
  try {
    playlists.value = await api.listPlaylists()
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
      <div class="sub-eyebrow mono" data-morph>[ AUDIO_LOG // VINYL &amp; ANISONG ]</div>
      <h1 class="sub-title" data-morph>PLAYLIST ARCHIVE</h1>
      <p class="sub-desc" data-morph>
        Curated tape sides, late-night city pop pressings, and high-headroom anime OST mixes.
      </p>
      <SlashDivider />
    </header>

    <div v-if="loading" class="state-msg mono">[ LOADING PLAYLIST_LOG // ... ]</div>

    <div v-else class="playlist-stack">
      <section v-for="pl in playlists" :key="pl.code" class="playlist-box" data-snap>
        <div class="playlist-bar mono">
          <span data-morph>[ {{ pl.code }} // {{ pl.date }} // {{ pl.duration }} ]</span>
          <div class="pl-tags">
            <span v-for="tag in pl.tags" :key="tag" class="text-red" data-morph>[{{ tag }}]</span>
          </div>
        </div>

        <div class="playlist-body">
          <h2 class="playlist-title" data-morph>{{ pl.title }}</h2>
          <p class="playlist-note">{{ pl.curator_note }}</p>

          <table class="track-table mono">
            <thead>
              <tr>
                <th class="col-no">#</th>
                <th>ARTIST</th>
                <th>TRACK</th>
                <th>SOURCE</th>
                <th class="col-num">BPM</th>
                <th class="col-num">LEN</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="track in pl.tracks" :key="track.no" class="track-row">
                <td class="col-no">{{ track.no }}</td>
                <td>{{ track.artist }}</td>
                <td class="track-name">{{ track.title }}</td>
                <td>{{ track.source }}</td>
                <td class="col-num">{{ track.bpm }}</td>
                <td class="col-num">{{ track.duration }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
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
  color: var(--ink-primary);
  font-size: 16px;
}

.state-msg {
  padding: 28px 0;
  color: var(--accent-blue);
}

.playlist-stack {
  display: flex;
  flex-direction: column;
  gap: 28px;
  margin-top: 26px;
}

.playlist-box {
  border: var(--border-ink);
  background: var(--bg-paper);
}

.playlist-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 16px;
  border-bottom: var(--border-ink);
  background: var(--bg-subtle);
  font-size: 12.5px;
  font-weight: 600;
}

.pl-tags {
  display: flex;
  gap: 8px;
}

.playlist-body {
  padding: 18px 20px 22px;
}

.playlist-title {
  margin: 0;
  font-family: var(--font-mono);
  font-size: 19px;
  color: var(--accent-blue);
}

.playlist-note {
  margin: 8px 0 18px;
  font-size: 15px;
  color: var(--ink-primary);
}

.track-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.track-table th {
  text-align: left;
  padding: 8px 10px;
  border-top: var(--border-ink);
  border-bottom: var(--border-ink);
  color: var(--accent-blue);
  font-weight: 700;
}

.track-table td {
  padding: 9px 10px;
  border-bottom: 1px solid var(--bg-subtle);
}

.track-row:hover {
  color: var(--accent-red);
}

.track-name {
  font-weight: 600;
}

.col-no {
  width: 44px;
}

.col-num {
  text-align: right !important;
  width: 72px;
}
</style>
