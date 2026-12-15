# 三道防翻车盲审闸门协议

本协议解决单一制作 Agent 自我检查时的确认偏误（盲区脑补）。每道闸门均遵循两条铁律：
1. **独立视角**：使用轻快只读子 Agent（如 `research` + `flash`）执行盲审，只给被审产物与客观核验清单，**不传制作对话历史，不提前告知“改了哪里”**。
2. **防死循环上限**：每道闸门最多返修 **1 轮**；若 1 轮返修后仍有硬伤，立刻停下把具体失败点与备选方案交用户拍板，绝不无限重试烧积分或堆上下文。

---

## 闸门 1：开拍前 0 积分盲审（阻断 80% 穿帮于烧 Flow 之前）

### 触发时机
Step 1 完成官网调研、4K 静帧抠图、90° 俯拍底图、字体样张、配置 JSON 与全部 Flow 英文提示词草案之后，**打开 Google Flow 之前**。

### 必跑脚本
```bash
python3 scripts/inspect_assets_and_clips.py dark-check --inputs <cutout1.png> <cutout2.png> --output <work>/gate1_dark_check.jpg
python3 scripts/inspect_assets_and_clips.py lint-project --config <work>/project_config.json --brand "<当前品牌名>"
```

### 独立盲审子 Agent 核查清单（8 项硬门禁）
向只读子 Agent 仅提供：`产品官网真源摘要` + `4K 静帧与暗底抠图图` + `90° 俯拍图` + `字体样张` + `project_config.json` + `Flow 英文提示词`，要求只输出纯文本 PASS/FAIL 表：

1. **零色调串味**：色盘是否来自本品牌当季产品真实风味，未沿用参考片色调，也未强塞企业 App 死板 Logo 色。
2. **零旧品牌残留**：静帧、配置字段、装饰元素中无任何其他品牌残留（如西米圆点、无关坚果、旧 Slogan、旧色值）。
3. **质地档位正确**：食品/饮品每镜严格对应「稀液态 / 浓酱态 / 实心厚酪 / 打发奶油」或干态原料；美妆/科技无食品词混入。
4. **物理常识零违背**：无咖啡豆/坚果泡水冒泡、无白色食物配纯白底、无失真植物形态。
5. **异形品锁定 I2V**：造型特殊的蛋糕、可颂、异形瓶或精密硬件已标记走「先首帧图再 I2V」，不赌纯文生。
6. **抠图与 90° 俯拍合格**：深暗底上零明显白边/漏抠；俯拍桌面严格 90° 垂直、单颗原料大到约占画宽 20%、满版铺开不露光板木桌。
7. **手部卫生与比例正确**：0 裸手/指甲，必须扶签时已写死戴手套与安全空隙；各镜画幅比例与剪辑包要求一致（如 `pack_01` 中 S3–S5 为 `9:16`，S6 上半屏为 `16:9`）。
8. **控音咒语完整**：每条 Flow 英文提示词均包含纯干 ASMR 音效描述与 `strictly NO background music, NO piano, NO voices`。

### 放行条件
盲审 8/8 PASS → 将静帧预览、字体样张、幕间文案与提示词草案交用户确认 → 收到明确确认后才进入 Step 3。

---

## 闸门 2：Veo 12 帧高密度验片、零积分截窗与音轨鉴纯

### 触发时机
Google Flow 全部肉片下载到本地之后，合片工程组装之前。

### 必跑脚本
```bash
# 对每条下载原片均匀抽 12 帧，并可选并排贴入对应前景 4K 静帧对照变形
python3 scripts/inspect_assets_and_clips.py strip12 --video <clip.mp4> --ref-image <hero_still.png> --output <work>/gate2_<shot>_12f.jpg

# 对 5 条原片音轨做响度、静音占比与谐波音乐污染初筛
python3 scripts/inspect_assets_and_clips.py audio-check --videos <clip1.mp4> <clip2.mp4> ... --output <work>/gate2_audio_report.json
```

### 决策逻辑（优先零积分截窗，而非盲目重拍）
1. **找 2 秒完美安全窗**：Veo 默认生成 8 秒，每幕通常仅需 1.8–2.6 秒。由独立只读子 Agent 对照前景真品图逐帧核验 12 帧条带：
   - 标出每帧状态（绿=纯净可用 / 红=变形、凭空冒籽、起疙瘩、露裸手、液体崩坏）；
   - 若存在连续 `>= 目标幕长` 的绿框区间（例如 `2.4s–4.6s` 完美、`5.2s` 后才穿帮），直接记录 `[trim_start, trim_end]`，**0 额外积分截断救回满分镜头**；
   - 仅在整条 8 秒均无连续干净窗口时，才对单镜定向修正 Prompt 重拍（最多 1 轮）。
2. **音轨鉴纯**：
   - 凡 `audio-check` 提示含明显持续旋律/钢琴/人声，或听感夹带背景音乐的轨道，直接**丢弃该轨原声**，绝不硬混进 BGM 造成和声打架；
   - 只提取 100% 纯净的水花、奶浪、咔嚓、机械咔嗒 Foley 音效，精准对齐动作瞬间，并让 BGM 在该瞬间自动压低 `3–6 dB`。
3. **BGM 试听拍板**：更换或新选 BGM 前，先截取 20 秒高潮小样给用户试听确认，避免曲风偏慢或风格跑偏拉低质感。

---

## 闸门 3：代码机检 + 9 宫格终审（确认无瑕再导 50fps 终版）

### 触发时机
所有静帧、字体、截窗肉片与混音装入 Remotion / FFmpeg 工程之后，正式全片 50fps 渲染之前。

### 必跑脚本
```bash
# 1. 自动扫描旧品牌词残留、缺资产路径、字底 WCAG 对比度不足（目标 >= 4.5:1，大字 >= 3.0:1）
python3 scripts/inspect_assets_and_clips.py lint-project --config <work>/project_config.json --brand "<当前品牌名>" --code-dir <work>/src

# 2. 抽取全片关键幕生成 9 宫格终审图
python3 scripts/inspect_assets_and_clips.py contact9 --video <work>/preview_draft.mp4 --timestamps <t1,t2,...,t9> --output <work>/gate3_contact9.jpg
```

### 放行条件
1. `lint-project` 返回 `0 ERROR`（零旧品牌残留、零断链素材、零低对比度贴字）。
2. 独立只读子 Agent 核验 9 宫格图：无文字被产品遮挡、主体居中对齐、中文字零乱码/缺字、转场无黑闪或穿帮。
3. 将 9 宫格预览交用户拍板确认（发现问题最多修 1 轮），确认后在本机（或环境已配置的远程 GPU 渲染节点）渲染最终 `1080×1920 @ 50fps` 成片，并复验成片时长、帧率、音画同步与响度（`-14 ~ -15 LUFS`，真峰值 `<= -1.0 dBFS`）。
