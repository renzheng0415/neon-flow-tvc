# 通用物理底线、品类隔离与 Google Flow 提示词规范

执行 Step 1（静态锁死）与 Step 3（Google Flow 拍肉片）前按需读取本文件。所有物理底线跨品类生效，流体与固态规则必须按单个镜头严格隔离，绝不跨镜头串用。

---

## 一、食品与饮品：4 种质地速查表

进入任何饮品或食品镜头前，先给该镜头主角定档，再写提示词；**禁止把稀液态模板硬套给固体甜品或烘焙品**。

| 质地档位 | 常见原料 | 正确拍法（写进 Prompt） | 严禁拍成（写进负向禁词） |
| --- | --- | --- | --- |
| **稀液态** | 鲜奶、茶汤、咖啡液、果汁、气泡水 | 底部连续腾浪、45° 侧光油润水花、清晰飞溅液滴；微距拍水下透光实拍 | 凝固泥块、塑料贴纸感水滴、悬浮断开液团 |
| **浓酱态** | 奶盖、焦糖酱、巧克力酱、果泥、蜂蜜 | 缓慢挂壁流淌、丝绒褶皱拉丝、重力黏稠下坠 | 稀薄水雾喷溅、清汤飞沫 |
| **实心厚酪** | 干巴酪酸奶、芝士块、厚冰激凌、布丁 | 哑光实心块，银勺/木勺缓慢挖出平滑凹坑或切出锐利断面 | **稀牛奶浪、挤奶油螺圈纹（裱花纹）** |
| **打发奶油** | 雪顶奶油、慕斯、轻乳酪奶泡 | 蓬松云朵软尖峰、轻盈细腻气孔质地 | 稀液滴落、硬蜡块 |

### 食品饮品额外 4 条物理铁律
1. **干态原料禁入水**：整颗烘焙咖啡豆、坚果、曲奇碎、脆片即使属于饮品原料，也必须拍 **100% 干态翻滚、下落或碰撞**，严禁泡进透明水柱里冒泡。
2. **写清植物/食材真实长相**：查官网与实拍照片核实原料形态再出图或写词（例如：舒展带锯齿的红茶枝叶，而非椭圆黑团或红色条状异物；鲜芒丁的纤维切面与红西柚晶莹果粒）。
3. **白食禁白底**：白色主体（鲜奶、厚酸奶、雪顶奶油、白巧克力、白色瓶身）严禁配纯白背景，强制使用高反差哑光底（暖砂岩、深摩卡、深红陶或品牌当季互补深色）。
4. **固体切面与吃法对齐现实**：切苹果糖、切芝士蛋糕、蘸厚酸奶必须遵循真实物理吃法与器具（100% 干爽浅色枫木案板、干净不锈钢厨刀、一刀垂直干脆切开），严禁让甜品凭空掉入水浪。

---

## 二、非食品品类隔离规则（美妆 / 消费硬件 / 户外箱包）

当目标 SKU 不是食品饮品时，停用食品质地词，改用对应物理规律：

| 品类 | Flow 2 秒肉片主攻画面 | 静帧 + 代码锁死部分 | 常见翻车点与禁词 |
| --- | --- | --- | --- |
| **美妆护肤** | 精华滴管垂滴、乳霜刮刀丝绒推开、水波涟漪折射、玻璃瓶光影扫过 | 瓶身丝印 Logo、色号字、成分表与居中定版 KV | 滴管液滴违背重力漂浮、瓶身文字融化、油腻塑料反光；写死 `ZERO distorted label, ZERO floating droplets` |
| **3C 科技 / 硬件** | 金属拉丝扫光、散热鳍片/镜头光圈微距开合、磁吸咔嗒贴合、流体散热颗粒 | 机身工业轮廓、精准按键接口、型号字标与参数卡片 | 接口变形、屏幕乱码、凭空长出多余按键；复杂机身必走**高清首帧 I2V** |
| **服饰 / 户外箱包** | 防泼水珠滚落面料、拉链金属齿顺滑拉合、扣具一键扣合、微距织物纤维迎风微动 | 整体版型、品牌织标/刺绣 Logo、颜色区块与定版 KV | 背带扭曲穿越包体、扣具结构融化；异形整包必走**高清首帧 I2V** |

---

## 三、跨品类通用 4 条铁律

### 1. 手部卫生红线
- **默认 0 手入画**：优先用勺柄、木签、刮刀、镊子或机械臂伸出画外驱动，完全避免 AI 生成手指穿帮与裸手掉价感。
- **必须露手时**（如扶木签切整颗苹果糖、拿产品演示）：强制写死佩戴**洁净食品级一次性手套**（美妆/科技可用洁净展示手套或无手指特写），只高握器具最末端并留出明确空气间距（如 `6cm air gap`），`ZERO bare skin, ZERO nails, ZERO contact with food`。

### 2. 异形与复杂成品强制走「首帧图生视频（I2V）」
- 纯液体、奶浪、干豆翻滚、面料水珠等无固定外轮廓镜头 → 纯文生视频（T2V），`x1` 起拍。
- 切水果、蘸酱、推开膏体、按压扣具等交互镜头 → 直接开 **`x3` 并行盲选**，当场淘汰起疙瘩、变形或穿帮废片。
- 外形独特的烘焙品（半熟芝士、可颂、造型蛋糕）、异形瓶身或精密硬件 → **严禁赌纯文生**，必须先由 Gemini 4 Neon 生成精准 4K 首帧，确认外轮廓与前景真品一致后，再进 Google Flow 走 **首帧图生视频（I2V）**。

### 3. 配色与 90° 满版俯拍标尺
- **一牌一策色盘**：色盘严格跟随当季产品风味、真实原料与官网当季海报，不把企业 App 死板主色（如电光蓝、高饱和红）硬贴进暖调画面；透明杯身线条 Logo 须与真实门店杯一致。
- **90° 正俯拍桌面标尺**：用于下半屏或换杯舞台的俯拍底图，必须锁死：
  - 机位：`strict 90-degree top-down flat lay overhead shot`（严禁任何仰角或平视透视）；
  - 尺度：单颗主角原料（坚果/果块/咖啡豆/核心配件）大到占画面宽度约 **18%–22%**；
  - 铺陈：满版铺开至画面四边，确保下半屏裁切后产品杯/主体直接压在丰富原料上，绝不出现光板木桌。

### 4. Google Flow 5 块英文 Prompt 公式与控音咒语

所有送入 Google Flow（Veo 3.1）的英文提示词统一由以下 5 块组成：

```text
[1. 镜头规格与版式留白] 1000fps macro slow-motion + 比例（9:16 vertical / 16:9 horizontal）+ 高反差哑光底 + 顶部留白 26% 给代码大字（clean uncluttered top 26% for typography）
+ [2. 主体与真实物理质地] 精确到成分/表层光泽/容器或案板干燥状态，严格对齐质地档位
+ [3. 单一连续物理动作] 8 秒内只做 1 个清晰、合乎重力的连续动作，不堆砌多个转场
+ [4. 硬性负向禁词] ZERO hands（或戴手套高握规范）, ZERO cups/bottles（纯原料镜）, ZERO bare skin, ZERO nails, ZERO text, ZERO watermarks + 本品类专属禁词
+ [5. 控音后缀] Pure close-up dry ASMR foley ONLY: <具体真实物理声响>, strictly NO background music, NO piano, NO synthesizer, NO voices.
```

#### 标准范例 A：饮品奶浪（9:16 · T2V · `x1`）
```text
Commercial 1000fps macro slow-motion beverage shot, 9:16 vertical. Warm muted cream-sandstone matte backdrop with 45-degree side light, clean uncluttered top 26% for typography. A massive, glossy pure ivory fresh milk wave surges smoothly upward from a continuous bottom milk base under real gravity, filling 70% of the frame with crisp droplets. STRICTLY NOT white-on-white, ZERO bottles, ZERO cups, ZERO hands, no text, no watermarks. Pure close-up dry ASMR foley ONLY: lush thick milk wave surge and soft droplets, strictly NO background music, NO piano, NO voices.
```

#### 标准范例 B：固体切面交互（9:16 · T2V 或 I2V · `x3`）
```text
Single unbroken 1000fps macro slow-motion food shot, 9:16 vertical. Deep crimson matte backdrop, clean top 26% for text, 100% bone-dry pale maple wood board. A whole red Fuji candied apple with perfectly smooth mirror-glossy ruby hard sugar glaze on a long wooden stick. A hand wearing a clean food-grade disposable glove grips ONLY the very top end of the stick with a 6cm air gap — ZERO contact with the apple. A stainless-steel chef knife makes ONE clean off-center vertical slice, shattering the thin glass sugar shell and revealing pure white seedless apple flesh. ZERO bare skin, ZERO nails, ZERO apple seeds, ZERO bumpy glaze, no text. Pure close-up ASMR foley ONLY: loud glassy sugar crack and crisp fresh apple slice, strictly NO music, NO piano, NO voices.
```

#### 标准范例 C：换杯舞台上半屏流体（16:9 横屏 · T2V · `x1`）
```text
Commercial 1000fps macro slow-motion fluid swirl shot, 16:9 horizontal widescreen. Rich golden roasted caramel-cream liquid swirling smoothly across the full frame with subtle specular highlights, silky continuous motion filling 100% of frame height. ZERO cups, ZERO logos, ZERO hands, ZERO floating solid bubbles, no text, no watermarks. Pure close-up dry ASMR foley ONLY: smooth velvety liquid swirl and gentle pour, strictly NO background music, NO piano, NO voices.
```
