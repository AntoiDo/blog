export type PostType = 'article' | 'about'
export type PostStatus = 'draft' | 'published'

export interface PostSummary {
  id: number
  slug: string
  type: PostType
  title: string
  summary: string
  tags: string[]
  status: PostStatus
  reading_time: number
  category: string
  hex_code: string
  created_at: string
  updated_at: string
}

export interface PostNavLink {
  slug: string
  title: string
  created_at: string
}

export interface PostDetail extends PostSummary {
  content_md: string
  prev_post: PostNavLink | null
  next_post: PostNavLink | null
}

export interface PostListResponse {
  items: PostSummary[]
  page: number
  page_size: number
  total: number
  total_pages: number
  all_tags: string[]
  all_categories: string[]
}

export interface PostCreatePayload {
  slug?: string
  type?: PostType
  title: string
  summary?: string
  content_md: string
  tags?: string[]
  status?: PostStatus
  category?: string
  hex_code?: string
}

export interface PostUpdatePayload {
  slug?: string
  title?: string
  summary?: string
  content_md?: string
  tags?: string[]
  status?: PostStatus
  category?: string
  hex_code?: string
}

export interface MediaItem {
  id: number
  url: string
  filename: string
  mime_type: string
  size: number
  caption: string
  created_at: string
}

export interface AudioMeta {
  title: string | null
  artist: string | null
  duration: number
  cover_url: string | null
}

export interface MediaUploadResponse extends MediaItem {
  media_kind: 'image' | 'audio'
  markdown_snippet: string | null
  audio_meta: AudioMeta | null
}

export interface TrackItem {
  id: number
  title: string
  artist: string
  audio_url: string
  cover_url: string
  duration: number
  sort_order: number
  created_at: string
}

export interface TrackCreatePayload {
  title: string
  artist?: string
  audio_url: string
  cover_url?: string
  duration?: number
  sort_order?: number
}

export interface TrackUpdatePayload {
  title?: string
  artist?: string
  audio_url?: string
  cover_url?: string
  duration?: number
  sort_order?: number
}

export interface LinkItem {
  id: number
  name: string
  url: string
  description: string
  category: string
  sort_order: number
  created_at: string
}

export interface LinkGroup {
  category: string
  items: LinkItem[]
}

export interface LinksResponse {
  items: LinkItem[]
  groups: LinkGroup[]
}

export interface LinkCreatePayload {
  name: string
  url: string
  description?: string
  category?: string
  sort_order?: number
}

export interface LinkUpdatePayload {
  name?: string
  url?: string
  description?: string
  category?: string
  sort_order?: number
}

export interface HeroAsciiResponse {
  ascii_art: string
  cols: number
  rows: number
  source_file: string
  output_file: string
}

export interface SiteMetaResponse {
  brand: string
  hero_title: string
  hero_subtitle: string
  hero_description: string
  hero_est: string
  hero_tag: string
  article_count: number
  status: string
}

export function formatDateDot(iso: string): string {
  if (!iso) return ''
  const match = iso.match(/^(\d{4})-(\d{2})-(\d{2})/)
  if (match) return `${match[1]}.${match[2]}.${match[3]}`
  return iso.slice(0, 10)
}

export function formatDuration(seconds: number): string {
  const safe = Math.max(0, Math.floor(seconds || 0))
  const m = Math.floor(safe / 60)
  const s = safe % 60
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
}

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    credentials: 'include',
    ...init,
  })
  if (!res.ok) {
    let detail = res.statusText
    try {
      const errJson = await res.json()
      if (errJson?.detail) {
        detail = typeof errJson.detail === 'string' ? errJson.detail : JSON.stringify(errJson.detail)
      }
    } catch {
      const text = await res.text()
      if (text) detail = text
    }
    throw new Error(`HTTP ${res.status}: ${detail}`)
  }
  if (res.status === 204) {
    return undefined as T
  }
  return (await res.json()) as T
}

export const api = {
  // --- Site ---
  getHealth(): Promise<{ status: string; service: string; version: string }> {
    return requestJson('/api/health')
  },

  getSiteMeta(): Promise<SiteMetaResponse> {
    return requestJson('/api/site/meta')
  },

  getHeroAscii(): Promise<HeroAsciiResponse> {
    return requestJson('/api/site/hero-ascii')
  },

  // --- Auth ---
  getAuthMe(): Promise<{ authenticated: boolean }> {
    return requestJson('/api/auth/me')
  },

  login(password: string): Promise<{ authenticated: boolean }> {
    return requestJson('/api/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ password }),
    })
  },

  logout(): Promise<{ authenticated: boolean }> {
    return requestJson('/api/auth/logout', { method: 'POST' })
  },

  // --- Posts & About ---
  listPosts(
    params: {
      page?: number
      page_size?: number
      tag?: string
      category?: string
      q?: string
      include_drafts?: boolean
    } = {}
  ): Promise<PostListResponse> {
    const qs = new URLSearchParams()
    if (params.page) qs.set('page', String(params.page))
    if (params.page_size) qs.set('page_size', String(params.page_size))
    if (params.tag) qs.set('tag', params.tag)
    if (params.category) qs.set('category', params.category)
    if (params.q) qs.set('q', params.q)
    if (params.include_drafts) qs.set('include_drafts', 'true')
    const suffix = qs.toString() ? `?${qs.toString()}` : ''
    return requestJson(`/api/posts${suffix}`)
  },

  getPost(slug: string): Promise<PostDetail> {
    return requestJson(`/api/posts/${encodeURIComponent(slug)}`)
  },

  createPost(payload: PostCreatePayload): Promise<PostDetail> {
    return requestJson('/api/posts', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  },

  uploadMarkdownPost(file: File, overrides?: Partial<PostCreatePayload>): Promise<PostDetail> {
    const form = new FormData()
    form.append('file', file)
    if (overrides?.title) form.append('title', overrides.title)
    if (overrides?.slug) form.append('slug', overrides.slug)
    if (overrides?.summary) form.append('summary', overrides.summary)
    if (overrides?.category) form.append('category', overrides.category)
    if (overrides?.hex_code) form.append('hex_code', overrides.hex_code)
    if (overrides?.status) form.append('status', overrides.status)
    if (overrides?.tags && overrides.tags.length > 0) form.append('tags', overrides.tags.join(','))
    return requestJson('/api/posts', {
      method: 'POST',
      body: form,
    })
  },

  updatePost(id: number, payload: PostUpdatePayload): Promise<PostDetail> {
    return requestJson(`/api/posts/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  },

  deletePost(id: number): Promise<void> {
    return requestJson(`/api/posts/${id}`, { method: 'DELETE' })
  },

  getAbout(): Promise<PostDetail> {
    return requestJson('/api/about')
  },

  updateAbout(payload: PostUpdatePayload): Promise<PostDetail> {
    return requestJson('/api/about', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  },

  // --- Media ---
  listMedia(): Promise<MediaItem[]> {
    return requestJson('/api/media')
  },

  uploadMedia(file: File, caption = ''): Promise<MediaUploadResponse> {
    const form = new FormData()
    form.append('file', file)
    if (caption.trim()) form.append('caption', caption.trim())
    return requestJson('/api/media/upload', {
      method: 'POST',
      body: form,
    })
  },

  deleteMedia(id: number): Promise<void> {
    return requestJson(`/api/media/${id}`, { method: 'DELETE' })
  },

  // --- Tracks ---
  listTracks(): Promise<TrackItem[]> {
    return requestJson('/api/tracks')
  },

  createTrack(payload: TrackCreatePayload): Promise<TrackItem> {
    return requestJson('/api/tracks', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  },

  updateTrack(id: number, payload: TrackUpdatePayload): Promise<TrackItem> {
    return requestJson(`/api/tracks/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  },

  deleteTrack(id: number): Promise<void> {
    return requestJson(`/api/tracks/${id}`, { method: 'DELETE' })
  },

  // --- Links ---
  listLinks(category?: string): Promise<LinksResponse> {
    const suffix = category ? `?category=${encodeURIComponent(category)}` : ''
    return requestJson(`/api/links${suffix}`)
  },

  createLink(payload: LinkCreatePayload): Promise<LinkItem> {
    return requestJson('/api/links', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  },

  updateLink(id: number, payload: LinkUpdatePayload): Promise<LinkItem> {
    return requestJson(`/api/links/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  },

  deleteLink(id: number): Promise<void> {
    return requestJson(`/api/links/${id}`, { method: 'DELETE' })
  },
}
