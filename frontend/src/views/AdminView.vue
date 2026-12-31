<script setup lang="ts">
import { onMounted, ref } from 'vue'
import SlashDivider from '../components/SlashDivider.vue'
import {
  api,
  formatDateDot,
  formatDuration,
  type LinkItem,
  type PostStatus,
  type PostSummary,
  type TrackItem,
} from '../api/client'
import { playerStore } from '../stores/player'

type AdminTab = 'posts' | 'about' | 'tracks' | 'links'

const authenticated = ref(false)
const checkingAuth = ref(true)
const password = ref('')
const authError = ref('')
const notice = ref('')
const activeTab = ref<AdminTab>('posts')

const tabLabels: Record<AdminTab, string> = {
  posts: '文章',
  about: '关于',
  tracks: '音轨',
  links: '友链',
}

// --- Posts state ---
const posts = ref<PostSummary[]>([])
const editingPostId = ref<number | null>(null)
const isDraggingImg = ref(false)
const uploadingImg = ref(false)
const postForm = ref({
  title: '',
  slug: '',
  summary: '',
  category: 'TECH',
  hex_code: '0x2A',
  tagsText: '',
  status: 'published' as PostStatus,
  content_md: '',
})

// --- About state ---
const aboutForm = ref({
  title: 'ABOUT THIS ARCHIVE',
  summary: '',
  content_md: '',
})

// --- Tracks state ---
const tracks = ref<TrackItem[]>([])
const uploadingAudio = ref(false)
const trackForm = ref({
  title: '',
  artist: '',
  audio_url: '',
  cover_url: '',
  duration: 0,
  sort_order: 0,
})

// --- Links state ---
const links = ref<LinkItem[]>([])
const editingLinkId = ref<number | null>(null)
const linkForm = ref({
  name: '',
  url: '',
  description: '',
  category: 'FRIEND',
  sort_order: 0,
})

function flash(msg: string) {
  notice.value = msg
  window.setTimeout(() => {
    if (notice.value === msg) notice.value = ''
  }, 4000)
}

async function checkSession() {
  checkingAuth.value = true
  try {
    const res = await api.getAuthMe()
    authenticated.value = res.authenticated
    if (res.authenticated) {
      await loadAllAdminData()
    }
  } finally {
    checkingAuth.value = false
  }
}

async function handleLogin() {
  authError.value = ''
  try {
    await api.login(password.value)
    password.value = ''
    authenticated.value = true
    await loadAllAdminData()
    flash('[ 登录成功 // 会话已建立 ]')
  } catch (err) {
    authError.value = err instanceof Error ? err.message : '登录失败'
  }
}

async function handleLogout() {
  await api.logout()
  authenticated.value = false
  flash('[ 会话已退出 ]')
}

async function loadAllAdminData() {
  const [postsRes, aboutRes, tracksRes, linksRes] = await Promise.all([
    api.listPosts({ page: 1, page_size: 50, include_drafts: true }),
    api.getAbout(),
    api.listTracks(),
    api.listLinks(),
  ])
  posts.value = postsRes.items
  aboutForm.value = {
    title: aboutRes.title,
    summary: aboutRes.summary,
    content_md: aboutRes.content_md,
  }
  tracks.value = tracksRes
  links.value = linksRes.items
}

// --- Posts CRUD + .md upload + image drag-drop ---
function resetPostForm() {
  editingPostId.value = null
  postForm.value = {
    title: '',
    slug: '',
    summary: '',
    category: 'TECH',
    hex_code: '0x2A',
    tagsText: '',
    status: 'published',
    content_md: '',
  }
}

async function editPost(item: PostSummary) {
  const detail = await api.getPost(item.slug)
  editingPostId.value = detail.id
  postForm.value = {
    title: detail.title,
    slug: detail.slug,
    summary: detail.summary,
    category: detail.category,
    hex_code: detail.hex_code,
    tagsText: detail.tags.join(', '),
    status: detail.status,
    content_md: detail.content_md,
  }
}

async function savePost() {
  const tags = postForm.value.tagsText
    .split(',')
    .map((s) => s.trim())
    .filter(Boolean)

  try {
    if (editingPostId.value !== null) {
      await api.updatePost(editingPostId.value, {
        title: postForm.value.title,
        slug: postForm.value.slug || undefined,
        summary: postForm.value.summary,
        category: postForm.value.category,
        hex_code: postForm.value.hex_code,
        tags,
        status: postForm.value.status,
        content_md: postForm.value.content_md,
      })
      flash('[ 文章已更新 ]')
    } else {
      await api.createPost({
        title: postForm.value.title,
        slug: postForm.value.slug || undefined,
        summary: postForm.value.summary,
        category: postForm.value.category,
        hex_code: postForm.value.hex_code,
        tags,
        status: postForm.value.status,
        content_md: postForm.value.content_md,
      })
      flash('[ 文章已发布 ]')
    }
    resetPostForm()
    const res = await api.listPosts({ page: 1, page_size: 50, include_drafts: true })
    posts.value = res.items
  } catch (err) {
    flash(`[ 错误 // ${err instanceof Error ? err.message : '保存失败'} ]`)
  }
}

async function removePost(id: number) {
  if (!window.confirm('确定要永久删除这篇文章吗？')) return
  await api.deletePost(id)
  if (editingPostId.value === id) resetPostForm()
  posts.value = posts.value.filter((p) => p.id !== id)
  flash('[ 文章已删除 ]')
}

async function handleMdFileUpload(ev: Event) {
  const input = ev.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  try {
    const created = await api.uploadMarkdownPost(file)
    const res = await api.listPosts({ page: 1, page_size: 50, include_drafts: true })
    posts.value = res.items
    flash(`[ 已上传 .MD // ${created.slug} ]`)
  } catch (err) {
    flash(`[ 错误 // ${err instanceof Error ? err.message : 'MD 上传失败'} ]`)
  } finally {
    input.value = ''
  }
}

async function uploadImageAndCopy(file: File) {
  uploadingImg.value = true
  try {
    const res = await api.uploadMedia(file, file.name.replace(/\.[^.]+$/, ''))
    const snippet = res.markdown_snippet || `![](${res.url})`
    try {
      await navigator.clipboard.writeText(snippet)
      flash('[ 图片已上传，档案框 Markdown 已复制到剪贴板 ]')
    } catch {
      flash(`[ 图片已上传 // ${res.url} ]`)
    }
    postForm.value.content_md = postForm.value.content_md
      ? `${postForm.value.content_md}\n\n${snippet}\n`
      : `${snippet}\n`
  } catch (err) {
    flash(`[ 错误 // ${err instanceof Error ? err.message : '图片上传失败'} ]`)
  } finally {
    uploadingImg.value = false
  }
}

function onImageInputChange(ev: Event) {
  const input = ev.target as HTMLInputElement
  const file = input.files?.[0]
  if (file) uploadImageAndCopy(file)
  input.value = ''
}

function onImageDrop(ev: DragEvent) {
  isDraggingImg.value = false
  const file = ev.dataTransfer?.files?.[0]
  if (file) uploadImageAndCopy(file)
}

// --- About ---
async function saveAbout() {
  try {
    await api.updateAbout(aboutForm.value)
    flash('[ 关于页面已保存 ]')
  } catch (err) {
    flash(`[ 错误 // ${err instanceof Error ? err.message : '保存失败'} ]`)
  }
}

// --- Tracks ---
async function handleAudioUpload(ev: Event) {
  const input = ev.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  uploadingAudio.value = true
  try {
    const res = await api.uploadMedia(file, file.name)
    trackForm.value.audio_url = res.url
    const meta = res.audio_meta
    if (meta?.title) {
      trackForm.value.title = meta.title
    } else if (!trackForm.value.title) {
      trackForm.value.title = file.name.replace(/\.[^.]+$/, '')
    }
    if (meta?.artist) {
      trackForm.value.artist = meta.artist
    }
    if (meta?.duration) {
      trackForm.value.duration = meta.duration
    }
    if (meta?.cover_url) {
      trackForm.value.cover_url = meta.cover_url
    }
    const foundParts = [
      meta?.title ? '曲名' : null,
      meta?.artist ? '艺术家' : null,
      meta?.duration ? `时长 ${meta.duration}s` : null,
      meta?.cover_url ? '封面' : null,
    ].filter(Boolean)
    flash(
      foundParts.length > 0
        ? `[ 音频已上传 // 已自动读取：${foundParts.join('、')} ]`
        : `[ 音频已上传 // ${res.url} ]`
    )
  } catch (err) {
    flash(`[ 错误 // ${err instanceof Error ? err.message : '音频上传失败'} ]`)
  } finally {
    uploadingAudio.value = false
    input.value = ''
  }
}

async function addTrack() {
  try {
    await api.createTrack(trackForm.value)
    trackForm.value = {
      title: '',
      artist: '',
      audio_url: '',
      cover_url: '',
      duration: 0,
      sort_order: tracks.value.length,
    }
    tracks.value = await api.listTracks()
    await playerStore.loadTracks(true)
    flash('[ 音轨已添加 ]')
  } catch (err) {
    flash(`[ 错误 // ${err instanceof Error ? err.message : '添加失败'} ]`)
  }
}

async function removeTrack(id: number) {
  await api.deleteTrack(id)
  tracks.value = await api.listTracks()
  await playerStore.loadTracks(true)
  flash('[ 音轨已删除 ]')
}

// --- Links ---
function resetLinkForm() {
  editingLinkId.value = null
  linkForm.value = { name: '', url: '', description: '', category: 'FRIEND', sort_order: 0 }
}

function editLink(item: LinkItem) {
  editingLinkId.value = item.id
  linkForm.value = {
    name: item.name,
    url: item.url,
    description: item.description,
    category: item.category,
    sort_order: item.sort_order,
  }
}

async function saveLink() {
  try {
    if (editingLinkId.value !== null) {
      await api.updateLink(editingLinkId.value, linkForm.value)
      flash('[ 友链已更新 ]')
    } else {
      await api.createLink(linkForm.value)
      flash('[ 友链已添加 ]')
    }
    resetLinkForm()
    links.value = (await api.listLinks()).items
  } catch (err) {
    flash(`[ 错误 // ${err instanceof Error ? err.message : '保存失败'} ]`)
  }
}

async function removeLink(id: number) {
  await api.deleteLink(id)
  if (editingLinkId.value === id) resetLinkForm()
  links.value = (await api.listLinks()).items
  flash('[ 友链已删除 ]')
}

onMounted(checkSession)
</script>

<template>
  <div class="admin-page mono">
    <header class="admin-header">
      <div class="admin-header-row">
        <div>
          <div class="eyebrow">[ 管理终端 // 单作者后台 ]</div>
          <h1 class="admin-title">管理控制台</h1>
        </div>
        <button v-if="authenticated" type="button" class="riso-btn danger" @click="handleLogout">
          [ 退出登录 ]
        </button>
      </div>
      <SlashDivider />
    </header>

    <div v-if="notice" class="notice-bar">{{ notice }}</div>

    <div v-if="checkingAuth" class="state-msg">[ 正在校验会话 // ... ]</div>

    <!-- Login Gate -->
    <form v-else-if="!authenticated" class="login-box" @submit.prevent="handleLogin">
      <div class="box-bar">
        <span>[ 身份验证 // 需要管理口令 ]</span>
        <span class="text-red">[•]</span>
      </div>
      <div class="login-body">
        <label class="field">
          <span class="field-label">管理密码（.env）</span>
          <input
            v-model="password"
            type="password"
            autocomplete="current-password"
            placeholder="请输入管理密码..."
            required
          />
        </label>
        <div v-if="authError" class="text-red err-line">{{ authError }}</div>
        <button type="submit" class="riso-btn primary">登录验证 →</button>
      </div>
    </form>

    <!-- Authenticated Console -->
    <div v-else class="console-wrap">
      <nav class="admin-tabs">
        <button
          v-for="tab in (['posts', 'about', 'tracks', 'links'] as AdminTab[])"
          :key="tab"
          type="button"
          class="tab-btn"
          :class="{ active: activeTab === tab }"
          @click="activeTab = tab"
        >
          [ {{ tabLabels[tab] }} ]
        </button>
      </nav>

      <!-- TAB 1: POSTS -->
      <section v-if="activeTab === 'posts'" class="tab-panel">
        <div class="panel-box">
          <div class="box-bar">
            <span>{{ editingPostId ? `[ 编辑文章 #${editingPostId} ]` : '[ 新建文章 // MARKDOWN ]' }}</span>
            <label class="upload-inline-btn">
              [ ↑ 上传 .MD 文件 ]
              <input type="file" accept=".md,.markdown,.txt" hidden @change="handleMdFileUpload" />
            </label>
          </div>

          <form class="form-body" @submit.prevent="savePost">
            <div class="grid-4">
              <label class="field">
                <span class="field-label">标题 *</span>
                <input v-model="postForm.title" type="text" required />
              </label>
              <label class="field">
                <span class="field-label">别名 Slug（可选）</span>
                <input v-model="postForm.slug" type="text" placeholder="留空自动生成" />
              </label>
              <label class="field">
                <span class="field-label">分类</span>
                <input v-model="postForm.category" type="text" />
              </label>
              <label class="field">
                <span class="field-label">状态</span>
                <select v-model="postForm.status">
                  <option value="published">已发布</option>
                  <option value="draft">草稿</option>
                </select>
              </label>
            </div>

            <div class="grid-3">
              <label class="field">
                <span class="field-label">摘要</span>
                <input v-model="postForm.summary" type="text" />
              </label>
              <label class="field">
                <span class="field-label">标签（逗号分隔）</span>
                <input v-model="postForm.tagsText" type="text" placeholder="字符画, 早期网络, 文化" />
              </label>
              <label class="field">
                <span class="field-label">编号（HEX）</span>
                <input v-model="postForm.hex_code" type="text" />
              </label>
            </div>

            <!-- Drag & drop image uploader -->
            <div
              class="drop-zone"
              :class="{ dragging: isDraggingImg }"
              @dragover.prevent="isDraggingImg = true"
              @dragleave.prevent="isDraggingImg = false"
              @drop.prevent="onImageDrop"
            >
              <span>
                {{
                  uploadingImg
                    ? '[ 正在上传图片... ]'
                    : '[ 拖拽截图到此处 — 自动生成并复制档案框 Markdown 代码 ]'
                }}
              </span>
              <label class="riso-btn">
                选择图片
                <input type="file" accept="image/png,image/jpeg,image/webp,image/gif" hidden @change="onImageInputChange" />
              </label>
            </div>

            <label class="field">
              <span class="field-label">Markdown 正文 *</span>
              <textarea v-model="postForm.content_md" rows="12" required />
            </label>

            <div class="form-actions">
              <button v-if="editingPostId" type="button" class="riso-btn" @click="resetPostForm">
                取消编辑
              </button>
              <button type="submit" class="riso-btn primary">
                {{ editingPostId ? '更新文章 →' : '发布文章 →' }}
              </button>
            </div>
          </form>
        </div>

        <div class="panel-box">
          <div class="box-bar">
            <span>[ 全部文章 // {{ posts.length }} ]</span>
            <span class="text-red">[•]</span>
          </div>
          <table class="admin-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>日期</th>
                <th>标题</th>
                <th>状态</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="p in posts" :key="p.id">
                <td>#{{ p.id }}</td>
                <td>{{ formatDateDot(p.created_at) }}</td>
                <td>{{ p.title }}</td>
                <td :class="{ 'text-red': p.status === 'draft' }">
                  [{{ p.status === 'draft' ? '草稿' : '已发布' }}]
                </td>
                <td class="row-actions">
                  <button type="button" class="mini-btn" @click="editPost(p)">[编辑]</button>
                  <button type="button" class="mini-btn danger" @click="removePost(p.id)">[删除]</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <!-- TAB 2: ABOUT -->
      <section v-if="activeTab === 'about'" class="tab-panel">
        <div class="panel-box">
          <div class="box-bar">
            <span>[ 编辑关于页 // TYPE=ABOUT ]</span>
            <span class="text-red">[•]</span>
          </div>
          <form class="form-body" @submit.prevent="saveAbout">
            <label class="field">
              <span class="field-label">标题</span>
              <input v-model="aboutForm.title" type="text" required />
            </label>
            <label class="field">
              <span class="field-label">摘要</span>
              <input v-model="aboutForm.summary" type="text" />
            </label>
            <label class="field">
              <span class="field-label">关于页 Markdown</span>
              <textarea v-model="aboutForm.content_md" rows="14" required />
            </label>
            <div class="form-actions">
              <button type="submit" class="riso-btn primary">保存关于页 →</button>
            </div>
          </form>
        </div>
      </section>

      <!-- TAB 3: TRACKS -->
      <section v-if="activeTab === 'tracks'" class="tab-panel">
        <div class="panel-box">
          <div class="box-bar">
            <span>[ 添加音轨 // 播放列表 ]</span>
            <label class="upload-inline-btn">
              {{ uploadingAudio ? '[ 正在上传音频... ]' : '[ ↑ 上传音频（.MP3/.WAV/.OGG/.M4A）]' }}
              <input type="file" accept="audio/*" hidden @change="handleAudioUpload" />
            </label>
          </div>
          <form class="form-body" @submit.prevent="addTrack">
            <div class="grid-4">
              <label class="field">
                <span class="field-label">曲名 *</span>
                <input v-model="trackForm.title" type="text" required />
              </label>
              <label class="field">
                <span class="field-label">艺术家</span>
                <input v-model="trackForm.artist" type="text" />
              </label>
              <label class="field">
                <span class="field-label">时长（秒）</span>
                <input v-model.number="trackForm.duration" type="number" min="0" />
              </label>
              <label class="field">
                <span class="field-label">排序</span>
                <input v-model.number="trackForm.sort_order" type="number" />
              </label>
            </div>
            <div class="track-url-grid">
              <label class="field">
                <span class="field-label">音频地址 *</span>
                <input v-model="trackForm.audio_url" type="text" placeholder="/uploads/audio/... 或 https://..." required />
              </label>
              <label class="field">
                <span class="field-label">封面地址（可选）</span>
                <input v-model="trackForm.cover_url" type="text" placeholder="/uploads/images/... 或 https://..." />
              </label>
            </div>
            <div v-if="trackForm.cover_url" class="cover-preview-row">
              <img :src="trackForm.cover_url" alt="封面预览" class="cover-preview-img" />
              <span class="field-label">[ 已读取封面 // {{ trackForm.cover_url }} ]</span>
            </div>
            <div class="form-actions">
              <button type="submit" class="riso-btn primary">添加音轨 →</button>
            </div>
          </form>
        </div>

        <div class="panel-box">
          <div class="box-bar">
            <span>[ 全部音轨 // {{ tracks.length }} ]</span>
            <span class="text-red">[•]</span>
          </div>
          <table class="admin-table">
            <thead>
              <tr>
                <th>排序</th>
                <th>封面</th>
                <th>曲名</th>
                <th>艺术家</th>
                <th>时长</th>
                <th>地址</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="t in tracks" :key="t.id">
                <td>{{ t.sort_order }}</td>
                <td>
                  <img v-if="t.cover_url" :src="t.cover_url" :alt="t.title" class="track-thumb" />
                  <span v-else>—</span>
                </td>
                <td>{{ t.title }}</td>
                <td>{{ t.artist || '—' }}</td>
                <td>{{ t.duration ? formatDuration(t.duration) : '--:--' }}</td>
                <td class="url-cell">{{ t.audio_url }}</td>
                <td>
                  <button type="button" class="mini-btn danger" @click="removeTrack(t.id)">[删除]</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <!-- TAB 4: LINKS -->
      <section v-if="activeTab === 'links'" class="tab-panel">
        <div class="panel-box">
          <div class="box-bar">
            <span>{{ editingLinkId ? `[ 编辑友链 #${editingLinkId} ]` : '[ 添加外部链接 ]' }}</span>
            <span class="text-red">[•]</span>
          </div>
          <form class="form-body" @submit.prevent="saveLink">
            <div class="grid-4">
              <label class="field">
                <span class="field-label">名称 *</span>
                <input v-model="linkForm.name" type="text" required />
              </label>
              <label class="field">
                <span class="field-label">链接 URL *</span>
                <input v-model="linkForm.url" type="url" placeholder="https://..." required />
              </label>
              <label class="field">
                <span class="field-label">分类</span>
                <input v-model="linkForm.category" type="text" placeholder="友链 / 工具 / 归档" />
              </label>
              <label class="field">
                <span class="field-label">排序</span>
                <input v-model.number="linkForm.sort_order" type="number" />
              </label>
            </div>
            <label class="field">
              <span class="field-label">简介</span>
              <input v-model="linkForm.description" type="text" />
            </label>
            <div class="form-actions">
              <button v-if="editingLinkId" type="button" class="riso-btn" @click="resetLinkForm">
                取消
              </button>
              <button type="submit" class="riso-btn primary">
                {{ editingLinkId ? '更新友链 →' : '添加友链 →' }}
              </button>
            </div>
          </form>
        </div>

        <div class="panel-box">
          <div class="box-bar">
            <span>[ 全部友链 // {{ links.length }} ]</span>
            <span class="text-red">[•]</span>
          </div>
          <table class="admin-table">
            <thead>
              <tr>
                <th>分类</th>
                <th>排序</th>
                <th>名称</th>
                <th>地址</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="l in links" :key="l.id">
                <td>[{{ l.category }}]</td>
                <td>{{ l.sort_order }}</td>
                <td>{{ l.name }}</td>
                <td class="url-cell">{{ l.url }}</td>
                <td class="row-actions">
                  <button type="button" class="mini-btn" @click="editLink(l)">[编辑]</button>
                  <button type="button" class="mini-btn danger" @click="removeLink(l.id)">[删除]</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
.admin-page {
  max-width: 1180px;
  margin: 0 auto;
  padding: 32px 32px 72px;
}

.admin-header-row {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  margin-bottom: 14px;
}

.eyebrow {
  font-size: 12px;
  color: var(--accent-red);
  margin-bottom: 6px;
}

.admin-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: 38px;
  font-weight: 800;
  color: var(--accent-blue);
  line-height: 1;
}

.notice-bar {
  margin: 16px 0;
  padding: 10px 14px;
  border: 1px solid var(--accent-red);
  background: var(--bg-subtle);
  color: var(--accent-red);
  font-size: 12.5px;
  font-weight: 700;
}

.state-msg {
  padding: 24px 0;
  color: var(--accent-blue);
}

.login-box {
  max-width: 480px;
  margin: 32px auto;
  border: var(--border-ink);
  background: var(--bg-paper);
}

.login-body {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.err-line {
  font-size: 12.5px;
}

.admin-tabs {
  display: flex;
  gap: 10px;
  margin: 22px 0 20px;
}

.tab-btn {
  padding: 8px 16px;
  font-size: 12.5px;
  font-weight: 700;
  color: var(--accent-blue);
  border: var(--border-ink);
  background: var(--bg-paper);
}

.tab-btn.active,
.tab-btn:hover {
  background: var(--accent-red);
  color: var(--bg-paper);
  border-color: var(--accent-red);
}

.tab-panel {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.panel-box {
  border: var(--border-ink);
  background: var(--bg-paper);
}

.box-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 14px;
  border-bottom: var(--border-ink);
  background: var(--bg-subtle);
  font-size: 12.5px;
  font-weight: 700;
}

.upload-inline-btn {
  cursor: pointer;
  color: var(--accent-red);
  font-weight: 700;
}

.upload-inline-btn:hover {
  text-decoration: underline;
}

.form-body {
  padding: 18px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.grid-4 {
  display: grid;
  grid-template-columns: 2fr 1.2fr 1fr 1fr;
  gap: 12px;
}

.grid-3 {
  display: grid;
  grid-template-columns: 2fr 1.4fr 0.7fr;
  gap: 12px;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.field-label {
  font-size: 11.5px;
  font-weight: 700;
  color: var(--accent-blue);
}

.field input,
.field textarea,
.field select {
  width: 100%;
  padding: 8px 10px;
  font-size: 13px;
  border: var(--border-ink);
  background: var(--bg-paper);
}

.drop-zone {
  padding: 14px 16px;
  border: 1px dashed var(--accent-blue);
  background: var(--bg-subtle);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  font-size: 12px;
  color: var(--accent-blue);
}

.drop-zone.dragging {
  border-color: var(--accent-red);
  color: var(--accent-red);
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.riso-btn {
  padding: 8px 16px;
  font-size: 12.5px;
  font-weight: 700;
  color: var(--accent-blue);
  border: var(--border-ink);
  background: var(--bg-paper);
  cursor: pointer;
}

.riso-btn:hover {
  background: var(--accent-blue);
  color: var(--bg-paper);
}

.riso-btn.primary {
  background: var(--accent-red);
  color: var(--bg-paper);
  border-color: var(--accent-red);
}

.riso-btn.primary:hover {
  background: var(--accent-blue);
  border-color: var(--accent-blue);
}

.riso-btn.danger {
  color: var(--accent-red);
  border-color: var(--accent-red);
}

.riso-btn.danger:hover {
  background: var(--accent-red);
  color: var(--bg-paper);
}

.admin-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12.5px;
}

.admin-table th {
  text-align: left;
  padding: 9px 12px;
  border-bottom: var(--border-ink);
  color: var(--accent-blue);
}

.admin-table td {
  padding: 9px 12px;
  border-bottom: 1px solid var(--bg-subtle);
}

.url-cell {
  max-width: 280px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.row-actions {
  display: flex;
  gap: 8px;
}

.mini-btn {
  padding: 2px 7px;
  font-size: 11.5px;
  font-weight: 700;
  border: var(--border-ink);
  color: var(--accent-blue);
  background: var(--bg-paper);
}

.mini-btn:hover {
  background: var(--accent-blue);
  color: var(--bg-paper);
}

.mini-btn.danger {
  color: var(--accent-red);
  border-color: var(--accent-red);
}

.mini-btn.danger:hover {
  background: var(--accent-red);
  color: var(--bg-paper);
}

.track-url-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.cover-preview-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 10px;
  border: var(--border-ink);
  background: var(--bg-subtle);
}

.cover-preview-img {
  width: 48px;
  height: 48px;
  object-fit: cover;
  border: var(--border-ink);
  flex-shrink: 0;
}

.track-thumb {
  width: 32px;
  height: 32px;
  object-fit: cover;
  border: var(--border-ink);
  display: block;
}
</style>
