<script setup lang="ts">
import { computed, ref } from 'vue'
import { formatDuration } from '../api/client'
import { playerStore } from '../stores/player'

const track = playerStore.currentTrack
const hasTracks = computed(() => playerStore.state.tracks.length > 0)

const trackEl = ref<HTMLElement | null>(null)
const isDragging = ref(false)
const dragRatio = ref(0)

const totalDuration = computed(() => playerStore.state.duration || track.value?.duration || 0)

const displayRatio = computed(() => {
  if (isDragging.value) return dragRatio.value
  if (totalDuration.value <= 0) return 0
  return Math.max(0, Math.min(1, playerStore.state.currentTime / totalDuration.value))
})

const progressPct = computed(() => displayRatio.value * 100)

const displayTime = computed(() => {
  if (isDragging.value) return dragRatio.value * totalDuration.value
  return playerStore.state.currentTime
})

function calcRatio(clientX: number): number {
  const bar = trackEl.value
  if (!bar) return 0
  const rect = bar.getBoundingClientRect()
  if (rect.width <= 0) return 0
  return Math.max(0, Math.min(1, (clientX - rect.left) / rect.width))
}

function onPointerDown(ev: PointerEvent) {
  if (totalDuration.value <= 0) return
  ev.preventDefault()
  const bar = ev.currentTarget as HTMLElement
  bar.setPointerCapture(ev.pointerId)
  isDragging.value = true
  dragRatio.value = calcRatio(ev.clientX)
}

function onPointerMove(ev: PointerEvent) {
  if (!isDragging.value) return
  dragRatio.value = calcRatio(ev.clientX)
}

function finishDrag(ev: PointerEvent) {
  if (!isDragging.value) return
  const finalRatio = calcRatio(ev.clientX)
  dragRatio.value = finalRatio
  isDragging.value = false
  playerStore.seek(finalRatio)
  const bar = ev.currentTarget as HTMLElement
  if (bar.hasPointerCapture(ev.pointerId)) {
    bar.releasePointerCapture(ev.pointerId)
  }
}

function onKeyDown(ev: KeyboardEvent) {
  if (totalDuration.value <= 0) return
  const step = 5 / totalDuration.value
  if (ev.key === 'ArrowRight') {
    ev.preventDefault()
    playerStore.seek(Math.min(1, displayRatio.value + step))
  } else if (ev.key === 'ArrowLeft') {
    ev.preventDefault()
    playerStore.seek(Math.max(0, displayRatio.value - step))
  }
}
</script>

<template>
  <aside v-if="hasTracks" class="player-bar mono" aria-label="Persistent Audio Deck">
    <div class="player-inner">
      <div class="player-controls">
        <button type="button" class="deck-btn" title="Previous" @click="playerStore.prevTrack">
          [&lt;&lt;]
        </button>
        <button
          type="button"
          class="deck-btn play-btn"
          :class="{ playing: playerStore.state.isPlaying }"
          @click="playerStore.togglePlay"
        >
          {{ playerStore.state.isPlaying ? '[ || PAUSE ]' : '[ ▶ PLAY ]' }}
        </button>
        <button type="button" class="deck-btn" title="Next" @click="playerStore.nextTrack">
          [&gt;&gt;]
        </button>
      </div>

      <div class="player-info">
        <img
          v-if="track?.cover_url"
          :src="track.cover_url"
          :alt="track.title"
          class="deck-cover"
        />
        <span class="deck-label text-red">[AUDIO_DECK]</span>
        <span class="track-label">
          {{ track ? `${track.artist ? track.artist + ' — ' : ''}${track.title}` : 'READY' }}
        </span>
        <span v-if="playerStore.state.error" class="text-red">
          // {{ playerStore.state.error }}
        </span>
      </div>

      <div class="player-progress-wrap">
        <div
          ref="trackEl"
          class="progress-hitbox"
          :class="{ dragging: isDragging }"
          role="slider"
          tabindex="0"
          aria-label="Audio progress"
          :aria-valuenow="Math.round(progressPct)"
          aria-valuemin="0"
          aria-valuemax="100"
          @pointerdown="onPointerDown"
          @pointermove="onPointerMove"
          @pointerup="finishDrag"
          @pointercancel="finishDrag"
          @keydown="onKeyDown"
        >
          <div class="progress-track">
            <div class="progress-fill" :style="{ width: `${progressPct}%` }" />
          </div>
          <div class="progress-thumb" :style="{ left: `${progressPct}%` }" />
        </div>
        <span class="time-readout">
          {{ formatDuration(displayTime) }} /
          {{ formatDuration(totalDuration) }}
        </span>
      </div>

      <RouterLink to="/playlists" class="deck-link">[PLAYLIST]</RouterLink>
    </div>
  </aside>
</template>

<style scoped>
.player-bar {
  position: sticky;
  bottom: 0;
  z-index: 55;
  width: 100%;
  background: var(--bg-paper);
  border-top: var(--border-ink);
}

.player-inner {
  max-width: var(--page-max-width);
  margin: 0 auto;
  padding: 8px 32px;
  display: flex;
  align-items: center;
  gap: 18px;
  font-size: 12px;
}

.player-controls {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-shrink: 0;
}

.deck-btn {
  padding: 3px 8px;
  font-size: 11.5px;
  font-weight: 700;
  border: var(--border-ink);
  color: var(--accent-blue);
  background: var(--bg-paper);
}

.deck-btn:hover,
.play-btn.playing {
  background: var(--accent-red);
  color: var(--bg-paper);
  border-color: var(--accent-red);
}

.player-info {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
  flex: 1;
  overflow: hidden;
  white-space: nowrap;
}

.deck-label {
  font-weight: 700;
  flex-shrink: 0;
}

.deck-cover {
  width: 28px;
  height: 28px;
  object-fit: cover;
  border: var(--border-ink);
  flex-shrink: 0;
}

.track-label {
  color: var(--ink-primary);
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
}

.player-progress-wrap {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}

.progress-hitbox {
  position: relative;
  width: 180px;
  height: 22px;
  display: flex;
  align-items: center;
  cursor: pointer;
  touch-action: none;
  user-select: none;
}

.progress-hitbox.dragging {
  cursor: grabbing;
}

.progress-track {
  width: 100%;
  height: 10px;
  border: var(--border-ink);
  background: var(--bg-subtle);
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: var(--accent-red);
}

.progress-thumb {
  position: absolute;
  top: 50%;
  width: 6px;
  height: 16px;
  background: var(--accent-blue);
  border: 1px solid var(--bg-paper);
  transform: translate(-50%, -50%);
  pointer-events: none;
}

.progress-hitbox:hover .progress-thumb,
.progress-hitbox.dragging .progress-thumb {
  background: var(--accent-red);
}

.time-readout {
  color: var(--accent-blue);
  min-width: 84px;
  text-align: right;
}

.deck-link {
  color: var(--accent-blue);
  font-weight: 700;
  flex-shrink: 0;
}

.deck-link:hover {
  color: var(--accent-red);
  text-decoration: underline;
}
</style>
