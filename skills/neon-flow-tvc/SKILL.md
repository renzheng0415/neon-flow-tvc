---
name: neon-flow-tvc
description: 用 Gemini 4 Neon + Google Flow + 代码合片制作 15–30 秒商业产品 TVC 大片，并支持将新爆款参考片封装为可插拔剪辑包。当用户要为饮品、食品烘焙、美妆或消费科技产品做高质感商业短片、逐帧拆解参考广告或扩展剪辑模板包时使用。不用于地产楼盘概念片、城市锁弧片、口播或数字人短视频。
---

# neon-flow-tvc：Gemini 4 Neon + Google Flow 商业产品 TVC 工作流

面向品牌新品与单品/双 SKU 的零 AE 商业 TVC 生产系统。核心结构为「**三层混合管线 + 三道防翻车盲审闸门 + 1 个共享底座与 N 套可插拔剪辑包**」，把 70% 决定品牌感与文字锐度的画面锁定在 4K 静帧与代码中，只把最出彩的流体/物理切面/动态肉片交给 Google Flow，并回收其真实原生音效。

## 强制执行工具栈（不可替换）

1. **总控大脑、调研、4K 静帧与代码生成**：固定使用 **Gemini 4 Neon**（Antigravity 主对话）；内置生图出 4K 静帧与俯拍桌面；**三道独立盲审闸门**优先委派轻快只读子 Agent（不共享制作上下文），每关最多返修 1 轮，绝不死循环。
2. **动态肉片与原生 Foley 音效**：固定使用 **Google Flow**（`https://flow.google.com/`）；浏览器操作按环境可用性三级回退：**① 已安装 Ego Lite（`ego-browser`）时优先使用** → **② 未安装时回退到当前宿主的内置浏览器或浏览器自动化工具**（如 Antigravity 内置浏览器、Chrome DevTools MCP、Playwright 等）→ **③ 无可用浏览器自动化工具时，输出完整英文提示词与比例/条数清单，由用户在浏览器手动生成下载后交回本地目录接续 Step 4**。默认选 `Veo 3.1`（按镜头风险自动分 `x1` / `x3` 盲选与异形品 I2V 首帧锁形）。
3. **50fps 代码合片与混音渲染**：Remotion + FFmpeg 终版渲染默认在本机执行；若宿主环境已配置远程 GPU 渲染节点（如独立 Windows 渲染机），则遵循工作区算力分工优先派发远程渲染（离线说明后回退本机）。

## 适用边界与退出条件

- **适用**：饮品、食品与烘焙甜品、美妆护肤、日用消费品、3C 科技配件等 15–30 秒无口播/卡点商业 TVC（默认 `1080×1920 @ 50fps`，用户点名时可切 `16:9` 或 `24/30fps`）；以及将新参考广告逐帧拆解并封装为新剪辑包（`pack_02`、`pack_03`……）。
- **不适用（直接退出并转对应流程）**：
  - 开发商地产楼盘概念片/卖点动效广告 → 交给地产动效流程；
  - 城市/文旅「锁弧硬切」宣传片 → 交给城市宣传片流程；
  - 真人口播、数字人讲解、多步连续人物剧情表演（超过 4 秒复杂动作）或需要对外社媒发布 → 停止并告知边界。

## 双模式入口路由

先判断用户意图，进入对应模式，不同时混跑：

| 模式 | 触发信号 | 进入路径 |
| --- | --- | --- |
| **模式 A：制作商业 TVC** | 给出「品牌 + 1–2 个 SKU」，或「套用某参考片/某剪辑包给某产品拍广告」 | 先选剪辑包（查 `assets/packs/registry.json`，默认 `pack_01_8act_fastcut`），再跑 Step 0 → Step 5 |
| **模式 B：分析新参考片 / 扩充剪辑包** | 给出新参考视频，要求拆解或新增 `pack_02` / `pack_03` | 读取 [references/pack_expansion_spec.md](references/pack_expansion_spec.md)，先只分析评估不改 Skill，获确认后再封装并跑校验 |

## 必要输入与最少提问

开工前只核对 3 项硬输入，缺项才一次问清：
1. **目标品牌 + SKU 名称**（单品或双 SKU，明确产品物理形态：饮品 / 固体甜品烘焙 / 美妆 / 硬件）。
2. **是否公开在售**：公开发布产品直接联网查官网真成分、真实形态与当季海报色盘；**未公开保密新品**无法查官网时，必须立刻停下向用户索取一手白底图、材质/配料表与品牌色盘，严禁凭空编造。
3. **可选覆盖项**：默认走 `pack_01_8act_fastcut`（9:16、22 秒、50fps）与免版权快节奏商业 BGM；若用户已有参考片、自定义 `.mp3` 或特定画幅/帧率，优先沿用。

---

## 核心五步工作流（含三道强制闸门）

### Step 0：参考片量化拆解（无新参考片时直接复用选中剪辑包）
依据：逆向结构分解（将感性节奏量化为可执行时码与转场参数）。
- 若用户提供了新参考视频：先只分析、暂不生成素材。运行 `scripts/analyze_reference.py` 自动抽帧输出「9 镜分镜总览图」「转场逐帧放大条带」与时码 JSON。
- 明确拆出：**总幕数与起止秒/帧**、**转场手法与精确帧数**、**三层分工表**（哪些镜头走 4K 静帧抠图 + 代码动效稳住 Logo 与中文排版，哪些 2 秒动态肉片进 Google Flow）。
- 若直接套用已有剪辑包（默认 [assets/packs/pack_01_8act_fastcut/pack_spec.md](assets/packs/pack_01_8act_fastcut/pack_spec.md)），直接读取其幕数、比例分工与品牌中立 Schema，跳过重拆。
- **失效边界**：参考片为强人物台词/长剧情表演驱动时，纯节拍快剪拆解失效，停止并告知用户换路线。

### Step 1：品牌真源调研与 0 成本静态锁死（严禁先烧 Flow）
依据：关注点分离（固定物理底座，品牌视觉坚持一牌一策）。
1. **查官网真源**：联网核实每个 SKU 的真实配料/材质、食用或使用形态、真实容器外观与**当季产品海报色盘**。严禁沿用参考片色调，严禁硬套企业 App 死板 Logo 色。
2. **生成 0 成本静态资产与样张**：
   - 依据 [references/physics_and_texture_matrix.md](references/physics_and_texture_matrix.md) 写清真实原料形态（防茶叶团球、咖啡豆泡水、固体甜品错套液流），生成双品/单品 4K 静帧并自动抠透明底。
   - **俯拍桌面铁律**：90° 垂直正俯拍、单颗主角原料占画宽约 20%、满版铺开让产品直接压在原料上，杜绝平视裁切剩光板木桌。
   - 用本次产品主标题生成 **6–8 款本机字体同屏对比样张**供导演挑字体。
   - 运行 `scripts/inspect_assets_and_clips.py dark-check` 将全部抠图铺在纯深暗底上，排查白边、锯齿与漏抠。
3. **起草本片配置与 Flow 提示词**：严格按剪辑包 `template_config.schema.json` 填充本品牌字段（零旧品牌残留），并按 [references/physics_and_texture_matrix.md](references/physics_and_texture_matrix.md) 的「5 块英文公式 + 控音咒语」写出全部 Flow 英文提示词草案。

### Step 2：闸门 1 —— 开拍前独立盲审与导演拍板（0 视频积分拦截）
依据：独立检查与确认偏误隔离（防止制作者脑补掩盖残留与错位）。
- 完整细则见 [references/qa_gates_protocol.md](references/qa_gates_protocol.md) 第 1 节。
- 启动**独立只读子 Agent**（轻快模型，仅提供产品真源、静态图、暗底抠图图、配置 JSON 与提示词草案，不传制作对话），强制排查：色调串味、旧模板元素残留、错误质地档位、白食配白底、裸手风险、干豆泡水、空木桌、英文 Prompt 缺控音后缀。
- 盲审发现问题最多返修 **1 轮**；通过后将「静帧预览 + 字体样张 + 暗底抠图图 + 幕间文案与 Flow 提示词」交用户确认。**用户未拍板前，严禁打开 Google Flow 拍片。**

### Step 3：操作 Google Flow 自动拍肉片
依据：基于风险的分层并行抽样与首帧条件约束。
1. **三级浏览器入口选择**：
   - 若当前环境已装 `ego-browser`（Ego Lite），优先调用其打开 `https://flow.google.com/`；
   - 若未装 Ego Lite，回退使用当前宿主的内置浏览器或可用浏览器自动化工具打开 `https://flow.google.com/`；首次未登录时停下请用户手动登一次 Google 账号并点掉欢迎弹窗，收到「登好了」后接管建项目、选模型、切比例、填词、等渲染与下载；
   - 若环境无任何浏览器自动化能力，直接交付「分镜编号 + 比例 + 条数（`x1`/`x3`）+ 首帧图路径 + 完整英文 Prompt」清单，请用户在自己浏览器生成并下载至本地文件夹后，发路径接续 Step 4。
2. **比例与条数按风险分档**（详见 [references/physics_and_texture_matrix.md](references/physics_and_texture_matrix.md)）：
   - 纯流体、奶浪、干豆翻滚等稳定镜：`x1` 纯文生视频；
   - 切水果、蘸酱、机械开合等高风险交互镜：`x3` 并行盲选，一次淘汰废片；
   - 异形烘焙成品（蛋糕、可颂）或特定造型消费品/硬件：强制先生成准确高清首帧，走**首帧图生视频（I2V）**锁死外轮廓。
   - `pack_01` 比例锁死：S3–S5 用竖屏 `9:16`，S6 上半屏流体舞台用横屏 `16:9`。
3. 严守**手部卫生红线**：默认 0 手入画；必须扶签或手持时，强制写死戴食品级一次性手套高握最末端且与产品留出明显空隙。
4. 每条英文提示词末尾强制附加**纯干 ASMR 控音后缀**（只要真实水花/奶浪/咔嚓/机械声，严禁 BGM、钢琴与人声）。

### Step 4：闸门 2 —— 12 帧高密度验片、零积分截窗与音轨鉴纯
依据：时间窗截断过滤与信噪比门控。
- 完整细则见 [references/qa_gates_protocol.md](references/qa_gates_protocol.md) 第 2 节。
- 运行 `scripts/inspect_assets_and_clips.py strip12` 对每条 Flow 原片均匀抽 12 帧（必要时并排贴入前景 4K 静帧对照变形与穿帮）：
  - Veo 8 秒片通常只需 2 秒，若后半段变形/冒籽/穿帮，直接代码截断到干净时间窗（0 额外积分救片）；仅在全段无可用窗口时定向重拍，最多 **1 轮**。
- 运行 `scripts/inspect_assets_and_clips.py audio-check` 筛查原声纯度：剔除混入钢琴/音乐/人声的轨，只留 100% 纯净 Foley 音效。
- **BGM 试听门禁**：若更换自定义或新选免版权商业配乐，先让用户试听 20 秒高潮小样拍板，再按鼓点对齐混音（关键音效瞬间如切脆壳、砸水花自动压低 BGM 3–6 dB）。

### Step 5：闸门 3 —— 代码机检 + 9 宫格终审 → 代码合片导出 50fps 终版
依据：自动化回归门禁与视觉接触表验收。
- 完整细则见 [references/qa_gates_protocol.md](references/qa_gates_protocol.md) 第 3 节。
1. 将 4K 静帧、选中字体、截窗后的 Flow 肉片与纯净混音装入代码剪辑工程（Remotion / FFmpeg），在渲染前运行 `scripts/inspect_assets_and_clips.py lint-project` 自动扫描旧品牌残留词、未替换占位图与字底对比度。
2. 先导出 **1 张 9 宫格全片预览图**（`scripts/inspect_assets_and_clips.py contact9`）并经独立盲审子 Agent 与用户双确认（不遮字、主体居中、对比度足、无错字）；发现问题最多返修 **1 轮**。
3. 终审通过后，在本机（或环境已配置的远程 GPU 渲染节点）导出终版 `1080×1920 @ 50fps` `.mp4`（音频响度校准 `-14 ~ -15 LUFS`，真峰值 `<= -1.0 dBFS`，零削波），核验文件完整度与播放时长，交付成品路径与素材/截窗清单。**不擅自执行任何对外发布动作。**

---

## 按需读取清单

- 需要查食品 4 种质地档位、美妆/科技拍摄隔离规则、手部卫生红线、90° 俯拍标尺或 5 块英文 Prompt 范例 → 读取 [references/physics_and_texture_matrix.md](references/physics_and_texture_matrix.md)。
- 需要执行三道盲审闸门、派发只读盲审子 Agent 或判断截窗/返修上限 → 读取 [references/qa_gates_protocol.md](references/qa_gates_protocol.md)。
- 需要套用默认 8 幕 22 秒快剪模板 → 读取 [assets/packs/pack_01_8act_fastcut/pack_spec.md](assets/packs/pack_01_8act_fastcut/pack_spec.md) 与 [assets/packs/pack_01_8act_fastcut/template_config.schema.json](assets/packs/pack_01_8act_fastcut/template_config.schema.json)。
- 需要将新爆款参考片封装为 `pack_02` / `pack_03` → 读取 [references/pack_expansion_spec.md](references/pack_expansion_spec.md) 并运行 `scripts/verify_pack_registry.py`。
