import { computed, reactive } from 'vue'
import { api, type TrackItem } from '../api/client'

const audio = typeof window !== 'undefined' ? new Audio() : null
if (audio) {
  audio.preload = 'metadata'
}

const state = reactive({
  tracks: [] as TrackItem[],
  currentIndex: -1,
  isPlaying: false,
  currentTime: 0,
  duration: 0,
  loading: false,
  loaded: false,
  error: '',
})

if (audio) {
  audio.addEventListener('timeupdate', () => {
    state.currentTime = audio.currentTime || 0
  })
  audio.addEventListener('loadedmetadata', () => {
    if (Number.isFinite(audio.duration) && audio.duration > 0) {
      state.duration = audio.duration
    }
  })
  audio.addEventListener('play', () => {
    state.isPlaying = true
    state.error = ''
  })
  audio.addEventListener('pause', () => {
    state.isPlaying = false
  })
  audio.addEventListener('ended', () => {
    if (state.tracks.length > 0) {
      const nextIdx = (state.currentIndex + 1) % state.tracks.length
      playTrack(nextIdx)
    }
  })
  audio.addEventListener('error', () => {
    state.isPlaying = false
    state.error = 'AUDIO STREAM UNAVAILABLE'
  })
}

const currentTrack = computed<TrackItem | null>(() => {
  if (state.currentIndex < 0 || state.currentIndex >= state.tracks.length) return null
  return state.tracks[state.currentIndex]
})

async function loadTracks(force = false) {
  if (state.loaded && !force) return
  state.loading = true
  try {
    const prevId = currentTrack.value?.id ?? null
    const list = await api.listTracks()
    state.tracks = list
    state.loaded = true
    if (list.length === 0) {
      state.currentIndex = -1
    } else if (prevId !== null) {
      const found = list.findIndex((t) => t.id === prevId)
      state.currentIndex = found >= 0 ? found : 0
    } else if (state.currentIndex < 0) {
      state.currentIndex = 0
      state.duration = list[0].duration || 0
    }
  } catch {
    // Non-blocking if backend is temporarily offline
  } finally {
    state.loading = false
  }
}

function playTrack(index: number) {
  if (!audio || index < 0 || index >= state.tracks.length) return
  const target = state.tracks[index]
  const isSame = state.currentIndex === index && audio.src.endsWith(target.audio_url)
  state.currentIndex = index
  state.error = ''
  if (!isSame) {
    audio.src = target.audio_url
    state.currentTime = 0
    state.duration = target.duration || 0
  }
  audio.play().catch(() => {
    state.isPlaying = false
    state.error = 'PLAYBACK BLOCKED OR FAILED'
  })
}

function togglePlay() {
  if (!audio || state.tracks.length === 0) return
  if (state.currentIndex < 0) {
    playTrack(0)
    return
  }
  const track = state.tracks[state.currentIndex]
  if (!audio.src) {
    audio.src = track.audio_url
  }
  if (state.isPlaying) {
    audio.pause()
  } else {
    audio.play().catch(() => {
      state.isPlaying = false
      state.error = 'PLAYBACK BLOCKED OR FAILED'
    })
  }
}

function nextTrack() {
  if (state.tracks.length === 0) return
  const nextIdx = (state.currentIndex + 1) % state.tracks.length
  playTrack(nextIdx)
}

function prevTrack() {
  if (state.tracks.length === 0) return
  const prevIdx = (state.currentIndex - 1 + state.tracks.length) % state.tracks.length
  playTrack(prevIdx)
}

function seek(ratio: number) {
  if (!audio) return
  const total = state.duration || audio.duration || 0
  if (total <= 0) return
  const clamped = Math.max(0, Math.min(1, ratio))
  audio.currentTime = clamped * total
  state.currentTime = audio.currentTime
}

export const playerStore = {
  state,
  currentTrack,
  loadTracks,
  playTrack,
  togglePlay,
  nextTrack,
  prevTrack,
  seek,
}
