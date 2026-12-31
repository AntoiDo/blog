# Role & Design Philosophy
你是一位擅长独立出版物（Indie Zine）、孔版印刷（Risograph）与新粗野主义（Neo-Brutalism）美学的资深前端工程师与 UI 设计师。
请为我构建一个个人博客，核心设计原则为 **“外放内收”（Expressive Shell, Restrained Reading）**：
- **外壳与首页**：大胆、洒脱，融合 ASCII 字符画、位图抖动（Bitmap Dithering）纹理与重叠排版，呈现复古极客与独立小志质感。
- **正文阅读页**：克制、标准、高可读性，通过统一的色彩、零圆角硬朗边框和字符细节维持视觉连贯，绝不牺牲长文阅读体验。

---

# 1. Design Tokens (色彩与字体系统)

## Color Palette (严格限制在 Riso 三色体系内)
- `--bg-paper`: `#F5F4EF`（暖米白纸张底色，禁止使用纯白 `#FFFFFF`）
- `--ink-primary`: `#162032`（极深藏青/墨色，仅用于正文长文本，确保长时间阅读舒适）
- `--accent-blue`: `#0B4F9C`（钴蓝色，主结构色：用于大标题、所有 1px 边框、分割线、ASCII 字符画、导航链接、代码块框线）
- `--accent-red`: `#D62839`（猩红色，高饱和交互与强调色：用于 Hero 主标题、Hover 高亮、当前激活项、标签 Tag、超链接、选中文字背景）
- `--bg-subtle`: `#ECEAE2`（极浅米灰，仅用于代码块或引用块的微弱底色区分）

## Typography (字体搭配)
- **结构、导航、元数据、日期、标签、目录、代码**：使用等宽字体（如 `'JetBrains Mono', 'Fira Code', 'IBM Plex Mono', monospace`）。
- **正文与文章标题**：使用清晰、标准、易读的无衬线或衬线字体（中文优先 `'Noto Sans SC', 'PingFang SC'`，英文 `'Inter'`），行高 `1.75`–`1.8`，字号 `16px`–`17px`。
- **Hero 展示标题**：粗体几何无衬线体（如 `'Space Grotesk', 'Helvetica Neue', sans-serif`），字重 `700–900`，紧凑字距。

---

# 2. Core UI Rules (视觉铁律与禁忌)
- **严禁圆角**：全站所有容器、按钮、图片、代码块、标签统一 `border-radius: 0px`。
- **严禁现代柔和特效**：禁止使用 `box-shadow` 阴影、毛玻璃（`backdrop-filter`）、渐变色（`gradient`）和悬浮卡片。
- **边框规范**：所有分区、框线均使用利落的 `1px solid var(--accent-blue)`。
- **全局选中样式 (`::selection`)**：背景色为 `--accent-red`，文字为 `--bg-paper`。

---

# 3. Page Architecture (桌面端页面结构规范)

## A. 全局顶部导航栏 (Header)
- 高度紧凑，底部为 `1px solid var(--accent-blue)` 通栏实线。
- 左侧为等宽字体的站点标识（例如 `BLOG_ARCHIVE // v1.0 [•]`，方括号内圆点为红色）。
- 右侧为等宽大写导航链接（`HOME · ARTICLES · PROJECTS · ABOUT · RSS`），Hover 时变红并带下划线。

## B. 首页 (Homepage — 视觉外放区)
1. **Hero 首屏区域**：
   - 左右非对称构图，四周角落带有微妙的蓝色位图抖动（Bitmap Dithering）像素点阵纹理（可用 SVG/CSS 背景实现）。
   - **右侧/背景**：大面积钴蓝色（`--accent-blue`）的等宽 ASCII 字符画（预留 `<pre>` 容器，保持 `line-height: 1` 与防换行）。
   - **左侧前景**：醒目的猩红色（`--accent-red`）超大号主标题与副标题，允许局部大胆叠加（Overlap）在蓝色 ASCII 字符画的左上边缘，制造 Riso 套印错位感。
2. **文章列表 (Article Log)**：
   - 顶部栏标明 `[ RECENT ARTICLES // READ_LOG ]` 后接连续的蓝色斜杠 `/////////////////` 填充剩余宽度。
   - 列表采用高信息密度的表格/目录行形式，每行之间用 `1px solid var(--accent-blue)` 实线分隔。
   - 列布局：`日期 (等宽)` | `文章标题` | `标签 [TAG]` | `阅读时长`。
   - **交互状态**：鼠标 Hover 某一行时，整行文字变为 `--accent-red`，并在最左侧动态出现 `>>>` ASCII 箭头前缀。

## C. 正文阅读页 (Article Detail — 标准克制区)
1. **整体布局**：
   - 主阅读栏宽度严格控制在 `680px–720px`，留白充足，绝不出现文字重叠或干扰阅读的背景纹理。
   - 右侧留出固定定位（`sticky`）的极简等宽目录框（`[ TABLE OF CONTENTS ]`），外框 `1px solid var(--accent-blue)`，当前阅读章节标红并带 `>>>` 前缀。
2. **文章头部**：
   - 顶部返回链接（`← BACK TO ARTICLES`），下方为等宽元数据行（日期、分类、阅读时长、红色 `[TAG]`），再下方为钴蓝色大标题与简洁导语。
3. **Markdown 正文元素定制**：
   - **分割线 (`<hr>`)**：不渲染普通细线，改为渲染一行撑满容器宽度的蓝色等宽斜杠字符 `/////////////////////////`。
   - **引用块 (`blockquote`)**：`1px solid var(--accent-blue)` 直角框，左侧加粗为 `4px solid var(--accent-red)` 强调边，内边距舒适。
   - **代码块 (`pre/code`)**：`1px solid var(--accent-blue)` 直角框，顶部附带一条带底线的等宽标题栏（如 `[ CODE_LOG // FILENAME.TS ]`）。
   - **正文插图与技术截图（档案框装裱规范）**：
     - **核心原则**：严禁裸贴异色图片（尤其是深色 PPT、IDE 界面或高饱和彩色截图），也不要对技术图片强行施加变色滤镜以免失真。所有插图统一封装进一个 **“钴蓝直角档案框（Archival Figure Box）”** 组件中，用统一的 UI 外壳“收编”外部异色内容。
     - **顶部状态栏**：高度紧凑，底部带 `1px solid var(--accent-blue)` 分隔线；左侧为等宽字体的来源与编号标签（如 `[ SCREEN_CAPTURE // FIG 01 · SOURCE: VIDEO ]`），右侧点缀一个猩红色（`--accent-red`）指示点 `[•]`。
     - **装裱留白（Matting Padding）**：图片主体与 `1px solid var(--accent-blue)` 外框之间必须保留 `8px–12px` 的暖米白（`--bg-paper`）内边距，形成画廊装裱般的呼吸感，有效缓冲深色截图与浅色纸面之间的强烈明暗冲突。
     - **底部图注栏**：紧贴装裱区下方，顶部带 `1px solid var(--accent-blue)` 分隔线，使用等宽字体展示图注说明（如 `FIG 01 // 图像说明文字`）。

---

# 4. Page Transition & Motion System (栏目切换动效：原地字符坍缩与解码) - 

**动效哲学**：严禁使用现代网页常见的平滑缓动（`ease-in-out`）和柔和淡入淡出。所有动效必须具备**机械感、离散感与刻意掉帧（`steps()`）**，总切换时长严格控制在 **`300ms–380ms`** 以内，确保高频点击干脆利落。 - **顶部锚点与状态反馈**：切换栏目时，顶部 Header 保持绝对静止，仅将右上角状态文案短暂切红为 `[FETCHING_0x2A...]`，并让左侧 `[•]` 红点快速闪烁两下，切换完成后恢复 `[STATUS: ONLINE]`。 - **阶段一：退出坍缩（Collapse，约 `120ms`）**：  - 当前视图中的结构性文本（大标题、副标题、文章列表行、日期、标签等，可用 `data-morph` 属性标记）在**原地**进行信号衰减（禁止粒子四处乱飞或导致布局抖动）：文字按密度递减的 ASCII 字符阶梯快速替换（如 `原文字 → @ # M → / \ + → : ; . → 空格`）。  - 非文本容器（1px 蓝框、图片、ASCII 字符画区块）不做平滑渐变，而是使用 `steps(3)` 硬闪两下直接切出。 - **阶段二：进入解码（Decode，约 `200ms–240ms`）**：  - 新页面的 1px 钴蓝骨架瞬间硬切成型（Snap in）。  - 新页面带 `data-morph` 标记的标题、元数据与列表项，从短暂的 ASCII 噪点（`///`、`@#`）开始，**从左到右逐字解码**还原为真实中英文内容。 - **阅读与性能保护铁律**：  - **绝对禁止**对文章详情页的长篇正文段落（`<p>`、正文列表、代码块内部代码）施加字符乱码或解码动画，避免掉帧与视觉疲劳；长篇正文直接随容器干净利落地硬切显示即可。

# 5. Current Scope (当前阶段聚焦)

- **仅聚焦电脑端（Desktop）显示效果**：请以 `1280px–1440px` 桌面视口为基准进行精细排版，**暂时完全忽略移动端适配与响应式媒体查询**。
- 优先把桌面端的画面比例、Hero 区红蓝重叠层次、文章列表的 Hover 交互以及正文档案框的视觉质感做到极致；移动端适配留待后续阶段单独处理。



博客布局参考图片：

![content1](D:\009-markdown\graphs\content1-1798687932361.jpeg)

![content2](D:\009-markdown\graphs\content2-1798687932362.jpeg)

![home (2)](D:\009-markdown\graphs\home (2)-1798687932362.jpeg)