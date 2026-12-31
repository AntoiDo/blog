import MarkdownIt from 'markdown-it'

export interface TocItem {
  id: string
  text: string
  level: number
}

export interface RenderedArticle {
  html: string
  toc: TocItem[]
}

function escapeHtml(str: string): string {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

const SLASH_BAR = '/'.repeat(180)

export function renderArticleMarkdown(markdown: string): RenderedArticle {
  const toc: TocItem[] = []
  let headingCounter = 0

  const md = new MarkdownIt({
    html: false,
    linkify: true,
    typographer: false,
  })

  // Custom <hr> -> full-width cobalt-blue monospace slashes
  md.renderer.rules.hr = () => {
    return `<div class="riso-slash-divider" role="separator" aria-hidden="true">${SLASH_BAR}</div>\n`
  }

  // Track H2/H3 headings and attach stable IDs for sticky TOC scroll-spy
  md.renderer.rules.heading_open = (tokens, idx) => {
    const token = tokens[idx]
    const level = Number(token.tag.slice(1))
    const inlineToken = tokens[idx + 1]
    const headingText = inlineToken ? inlineToken.content.trim() : ''

    if (level === 2 || level === 3) {
      headingCounter += 1
      const id = `sec-${String(headingCounter).padStart(2, '0')}`
      toc.push({ id, text: headingText, level })
      return `<${token.tag} id="${id}">`
    }
    return `<${token.tag}>`
  }

  // Custom fenced code block -> [ CODE_LOG // FILENAME.EXT ]
  md.renderer.rules.fence = (tokens, idx) => {
    const token = tokens[idx]
    const info = token.info.trim()
    const code = token.content

    let label = 'PLAINTEXT'
    const titleMatch = info.match(/title=([^\s]+)/i)
    if (titleMatch && titleMatch[1]) {
      label = titleMatch[1].toUpperCase()
    } else if (info) {
      label = info.split(/\s+/)[0].toUpperCase()
    }

    const encodedCode = encodeURIComponent(code)
    return `<div class="code-log-box">
  <div class="code-log-header">
    <span>[ CODE_LOG // ${escapeHtml(label)} ]</span>
    <button type="button" class="code-copy-btn" data-copy-code="${encodedCode}">COPY</button>
  </div>
  <pre class="code-log-pre"><code class="code-log-code">${escapeHtml(code)}</code></pre>
</div>\n`
  }

  // Custom image renderer -> Cobalt Blue Archival Figure Box with matting padding
  // Supports: ![FIG 01 // caption | SCREEN_CAPTURE // FIG 01 · SOURCE: VIDEO](/static/figures/foo.png)
  md.renderer.rules.image = (tokens, idx) => {
    const token = tokens[idx]
    const src = token.attrGet('src') || ''
    const rawAlt = token.content || ''

    let caption = rawAlt.trim()
    let headerLabel = 'ARCHIVAL_FIG // PLATE'

    if (rawAlt.includes('|')) {
      const parts = rawAlt.split('|')
      caption = parts[0].trim()
      headerLabel = parts.slice(1).join('|').trim() || headerLabel
    }

    const captionHtml = caption
      ? `<figcaption class="archival-figure-caption">${escapeHtml(caption)}</figcaption>`
      : ''

    return `<figure class="archival-figure-box">
  <div class="archival-figure-header">
    <span class="archival-figure-meta">[ ${escapeHtml(headerLabel)} ]</span>
    <span class="archival-figure-dot" aria-hidden="true">[•]</span>
  </div>
  <div class="archival-figure-mat">
    <img src="${escapeHtml(src)}" alt="${escapeHtml(caption || headerLabel)}" loading="lazy" />
  </div>
  ${captionHtml}
</figure>`
  }

  // Unwrap standalone figure images wrapped in <p>...</p> so HTML is semantically valid
  const rawHtml = md.render(markdown)
  const cleanHtml = rawHtml.replace(/<p>(\s*<figure class="archival-figure-box">[\s\S]*?<\/figure>\s*)<\/p>/g, '$1')

  return {
    html: cleanHtml,
    toc,
  }
}
