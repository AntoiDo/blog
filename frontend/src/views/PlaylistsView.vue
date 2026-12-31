<script setup lang="ts">
import { nextTick, onMounted, ref } from 'vue'
import SlashDivider from '../components/SlashDivider.vue'
import { formatDuration } from '../api/client'
import { playerStore } from '../stores/player'
import { decodeView } from '../utils/risoTransition'

const rootRef = ref<HTMLElement | null>(null)

onMounted(async () => {
  await playerStore.loadTracks(true)
  await nextTick()
  if (rootRef.value) {
    decodeView(rootRef.value, 220, true)
  }
})
</script>

<template>
  <div ref="rootRef" class="sub-page">
    <header class="sub-header">
      <div class="sub-eyebrow mono" data-morph>[ AUDIO_LOG // PERSISTENT STREAM DECK ]</div>
      <h1 class="sub-title" data-morph>PLAYLIST ARCHIVE</h1>
      <p class="sub-desc" data-morph>
        我的小众宝藏音乐被你们发现又不小众了，我不听了
      </p>
      <SlashDivider />
    </header>

    <div v-if="playerStore.state.loading && playerStore.state.tracks.length === 0" class="state-msg mono">
      [ LOADING TRACK_LOG // ... ]
    </div>

    <div v-else-if="playerStore.state.tracks.length === 0" class="empty-box mono" data-snap>
      <div class="empty-bar">
        <span>[ TRACK_LOG // EMPTY ]</span>
        <span class="text-red">[•]</span>
      </div>
      <div class="empty-body">
        No audio tracks uploaded yet. Sign in at <code>/admin</code> to upload audio files and build your playlist.
      </div>
    </div>

    <section v-else class="playlist-box" data-snap>
      <div class="playlist-bar mono">
        <span data-morph>[ AUDIO_QUEUE // {{ String(playerStore.state.tracks.length).padStart(2, '0') }} TRACKS ]</span>
        <span class="text-red">[•]</span>
      </div>

      <div class="playlist-body">
        <table class="track-table mono">
          <thead>
            <tr>
              <th class="col-no">#</th>
              <th class="col-cover">COV</th>
              <th>TITLE</th>
              <th>ARTIST</th>
              <th class="col-num">LEN</th>
              <th class="col-act">DECK</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="(track, idx) in playerStore.state.tracks"
              :key="track.id"
              class="track-row"
              :class="{ active: playerStore.state.currentIndex === idx }"
              @click="playerStore.playTrack(idx)"
            >
              <td class="col-no">
                {{
                  playerStore.state.currentIndex === idx && playerStore.state.isPlaying
                    ? '>>>'
                    : String(idx + 1).padStart(2, '0')
                }}
              </td>
              <td class="col-cover">
                <img v-if="track.cover_url" :src="track.cover_url" :alt="track.title" class="track-cover" />
                <span v-else class="cover-empty">[•]</span>
              </td>
              <td class="track-name">{{ track.title }}</td>
              <td>{{ track.artist || '—' }}</td>
              <td class="col-num">{{ track.duration ? formatDuration(track.duration) : '--:--' }}</td>
              <td class="col-act">
                <button
                  type="button"
                  class="row-play-btn"
                  @click.stop="
                    playerStore.state.currentIndex === idx
                      ? playerStore.togglePlay()
                      : playerStore.playTrack(idx)
                  "
                >
                  {{
                    playerStore.state.currentIndex === idx && playerStore.state.isPlaying
                      ? '[PAUSE]'
                      : '[PLAY]'
                  }}
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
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

.empty-box,
.playlist-box {
  margin-top: 26px;
  border: var(--border-ink);
  background: var(--bg-paper);
}

.empty-bar,
.playlist-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 16px;
  border-bottom: var(--border-ink);
  background: var(--bg-subtle);
  font-size: 12.5px;
  font-weight: 700;
}

.empty-body {
  padding: 24px 20px;
  font-size: 13.5px;
  color: var(--ink-primary);
}

.playlist-body {
  padding: 16px 20px 22px;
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
  padding: 11px 10px;
  border-bottom: 1px solid var(--bg-subtle);
}

.track-row {
  cursor: pointer;
}

.track-row:hover,
.track-row.active {
  color: var(--accent-red);
}

.track-name {
  font-weight: 600;
}

.col-no {
  width: 52px;
  font-weight: 700;
}

.col-cover {
  width: 52px;
}

.track-cover {
  width: 34px;
  height: 34px;
  object-fit: cover;
  border: var(--border-ink);
  display: block;
}

.cover-empty {
  color: var(--accent-blue);
  font-size: 11px;
}

.col-num {
  text-align: right !important;
  width: 80px;
}

.col-act {
  text-align: right !important;
  width: 100px;
}

.row-play-btn {
  padding: 2px 8px;
  font-size: 11.5px;
  font-weight: 700;
  color: var(--accent-blue);
  border: var(--border-ink);
  background: var(--bg-paper);
}

.row-play-btn:hover {
  background: var(--accent-red);
  color: var(--bg-paper);
  border-color: var(--accent-red);
}
</style>
