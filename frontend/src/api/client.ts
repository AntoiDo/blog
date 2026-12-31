export interface ArticleSummary {
  id: number
  slug: string
  title: string
  subtitle: string
  category: string
  tags: string[]
  reading_time_min: number
  hex_code: string
  published_at: string
  is_featured: boolean
  views: number
}

export interface ArticleNavLink {
  slug: string
  title: string
  published_at: string
}

export interface ArticleDetail extends ArticleSummary {
  content_md: string
  prev_article: ArticleNavLink | null
  next_article: ArticleNavLink | null
}

export interface ArticleListResponse {
  items: ArticleSummary[]
  page: number
  page_size: number
  total: number
  total_pages: number
  all_tags: string[]
  all_categories: string[]
}

export interface ArticleCreatePayload {
  title: string
  subtitle: string
  category: string
  tags: string[]
  reading_time_min: number
  hex_code: string
  content_md: string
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
  visitors: number
  article_count: number
  status: string
}

export interface TrackItem {
  no: string
  artist: string
  title: string
  source: string
  bpm: number
  duration: string
}

export interface PlaylistItem {
  id: number
  code: string
  title: string
  date: string
  duration: string
  tags: string[]
  curator_note: string
  tracks: TrackItem[]
}

export interface ProjectItem {
  id: number
  code: string
  name: string
  status: string
  year: string
  stack: string[]
  summary: string
  highlights: string[]
  repo_url: string
}

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init)
  if (!res.ok) {
    const body = await res.text()
    throw new Error(`HTTP ${res.status}: ${body || res.statusText}`)
  }
  return (await res.json()) as T
}

export const api = {
  getHealth(): Promise<{ status: string; service: string; version: string }> {
    return requestJson('/api/health')
  },

  getSiteMeta(increment = false): Promise<SiteMetaResponse> {
    return requestJson(`/api/site/meta?increment=${increment ? 'true' : 'false'}`)
  },

  getHeroAscii(): Promise<HeroAsciiResponse> {
    return requestJson('/api/site/hero-ascii')
  },

  listArticles(params: {
    page?: number
    page_size?: number
    tag?: string
    category?: string
    q?: string
  } = {}): Promise<ArticleListResponse> {
    const qs = new URLSearchParams()
    if (params.page) qs.set('page', String(params.page))
    if (params.page_size) qs.set('page_size', String(params.page_size))
    if (params.tag) qs.set('tag', params.tag)
    if (params.category) qs.set('category', params.category)
    if (params.q) qs.set('q', params.q)
    const suffix = qs.toString() ? `?${qs.toString()}` : ''
    return requestJson(`/api/articles${suffix}`)
  },

  getArticle(slug: string): Promise<ArticleDetail> {
    return requestJson(`/api/articles/${encodeURIComponent(slug)}`)
  },

  createArticle(payload: ArticleCreatePayload): Promise<ArticleDetail> {
    return requestJson('/api/articles', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  },

  deleteArticle(slug: string): Promise<void> {
    return fetch(`/api/articles/${encodeURIComponent(slug)}`, { method: 'DELETE' }).then((r) => {
      if (!r.ok) throw new Error(`HTTP ${r.status}`)
    })
  },

  listPlaylists(): Promise<PlaylistItem[]> {
    return requestJson('/api/playlists')
  },

  listProjects(): Promise<ProjectItem[]> {
    return requestJson('/api/projects')
  },
}
