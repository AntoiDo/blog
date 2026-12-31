# Role & Context
你是一位擅长轻量级全栈架构的资深后端工程师。
当前项目是一个单人独立个人博客，**桌面端前端界面已初步构建完成**（Riso 红蓝米白配色、零圆角新粗野主义、方案一原地字符坍缩切换动效）。
本阶段任务是：**在完全不破坏现有前端视觉与动效的前提下，设计并实现一套极简、稳定、易维护的后端服务，并与现有前端完成联调。**

---

# 1. Tech Stack (按需修改括号内选项)
- **后端框架**：[推荐默认：Node.js (Hono / Express) 或 Python (FastAPI)，请优先与当前前端技术栈保持同语言以减少维护成本]
- **数据库**：SQLite（单文件数据库，零外部运维依赖）
- **文件存储**：先支持服务器本地静态目录存储（`/uploads/images` 与 `/uploads/audio`），代码层面抽象出 `StorageService` 接口，方便日后无缝迁移至 Cloudflare R2 / OSS。

---

# 2. Core Constraints (反臃肿铁律)
1. **单人极简鉴权**：全站只有我一位作者，**严禁设计多用户表、注册流程、角色权限系统（RBAC）**。管理员凭证（密码哈希或 Admin Token）直接通过 `.env` 环境变量配置；登录接口校验通过后签发 `HttpOnly` Cookie（或 JWT），仅拦截写入类接口（POST / PUT / DELETE）。
2. **不做冗余社交功能**：严禁添加评论区、点赞、收藏、访问统计报表等未要求的功能。
3. **Markdown 优先**：文章与个人介绍均以原始 Markdown 文本存储，支持直接粘贴文本或上传 `.md` 文件（自动解析 Frontmatter 中的标题、日期、标签更佳）。
4. **切页不断音前提**：音乐播放器的歌单接口需支持前端全局持久化状态读取，确保切换文章/栏目时音频流不中断。

---

# 3. Database Schema (4 张核心表)

1. **`posts`（文章与关于页）**
   - `id` (PK), `slug` (UNIQUE, URL 标识), `type` (`'article'` | `'about'`), `title`, `summary`, `content_md`, `tags` (JSON 数组或逗号分隔), `status` (`'draft'` | `'published'`), `reading_time` (自动按字数估算), `created_at`, `updated_at`
2. **`media`（图片与音频资源记录）**
   - `id` (PK), `url`, `filename`, `mime_type`, `size`, `caption` (可选图注), `created_at`
3. **`tracks`（可选模块：音乐播放器歌单）**
   - `id` (PK), `title`, `artist`, `audio_url`, `duration`, `sort_order`, `created_at`
4. **`links`（可选模块：友链与外部链接）**
   - `id` (PK), `name`, `url`, `description`, `category` (如 `FRIEND` / `TOOL` / `ARCHIVE`), `sort_order`, `created_at`

---

# 4. RESTful API Specification

### 公开只读接口 (Public)
- `GET /api/posts`：获取已发布文章列表（支持 `?tag=` 筛选与简单分页，不返回冗长的 `content_md` 字段，只返回元数据与摘要）。
- `GET /api/posts/:slug`：获取单篇文章完整内容（含 `content_md`）。
- `GET /api/about`：获取个人介绍页的 Markdown 内容。
- `GET /api/tracks`：按 `sort_order` 获取音乐播放器歌单。
- `GET /api/links`：按 `sort_order` 获取分组后的相关链接。

### 管理员写入接口 (Protected — 需鉴权中间件)
- `POST /api/auth/login` & `POST /api/auth/logout` & `GET /api/auth/me`
- `POST /api/posts` / `PUT /api/posts/:id` / `DELETE /api/posts/:id`：新增（支持 JSON 或 `.md` 文件上传）、编辑、删除文章或更新 `about` 页。
- `POST /api/media/upload`：上传技术截图或音频文件，校验文件类型与大小，返回可直接插入 Markdown 的 `url`（以及适配正文“档案框组件”的默认图注格式）。
- `POST /api/tracks` / `DELETE /api/tracks/:id`：管理歌单曲目。
- `POST /api/links` / `PUT /api/links/:id` / `DELETE /api/links/:id`：管理相关链接。

---

# 5. Admin Upload Page (极简后台入口)
- 需要提供一个隐藏路由（如 `/admin`）用于登录、上传/编辑 Markdown 文章、拖拽上传截图（上传后自动复制 Markdown 图片语法到剪贴板）、以及管理歌单和链接。
- **样式要求**：`/admin` 页面直接沿用全站现有的 Riso 配色（`#F5F4EF` 底、`#0B4F9C` 1px 直角框、`#D62839` 强调色、等宽字体），保持极简终端表单风格，不要引入第三方后台 UI 组件库。

---

# 6. Execution Workflow (分步执行要求)
**请不要一次性生成所有文件**，严格按以下 4 步推进，每完成一步暂停等我确认：
1. **Step 1（现状扫描与方案确认）**：先读取现有项目目录与前端代码，提出与当前项目最匹配的后端目录结构、技术栈选型与数据模型文件，等待我确认。
2. **Step 2（核心底座与文章接口）**：搭建后端服务、初始化 SQLite 表结构、写入 2~3 篇包含技术截图的 Seed 测试数据，并完成鉴权、文章 CRUD、关于页与图片上传接口。
3. **Step 3（可选模块接口）**：补全 `tracks`（音乐歌单）与 `links`（相关链接）接口及音频上传支持。
4. **Step 4（前后端联调与后台页）**：将现有前端的静态模拟数据替换为真实 API 请求，并搭建极简的 `/admin` 上传管理页。