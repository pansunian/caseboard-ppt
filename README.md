# caseboard-ppt

**从真实项目素材到评奖案例板，再到可编辑的 PowerPoint。**

用真实照片、品牌物料和可核实的数据，设计一张能讲清项目创意、实施方式与效果的案例板。可用于评奖、客户提案和项目复盘。默认画布为 1920 × 1080，有指定尺寸时按要求设计。

只要设计图就交付图片。需要 PowerPoint 时，通常在确认图片后按原稿分层重构、回渲和验收。一个 Skill 包含全部四个阶段，无需额外的 PPT 技能或私人参考库。

## v0.17.1 设计更新

- **文字跟着内容走。** 全案背景可以连读，具体动作可以就近说明。拆开会误解因果或范围时保留整段。见[中文排版与验收](skills/caseboard-ppt/references/03-typography-and-metrics.md)。
- **照片让人看出差异。** 同机位拍不同作品值得保留。需要比较时可以等大，需要解释操作时可以让关键近景成为主图。见[组照与场景](skills/caseboard-ppt/references/02-composition-and-ref.md#4-组照与场景)。
- **只有名称也能设计题字。** 在品牌允许时，从项目原件里找字形线索，拿真实名称和朴素排字对照。已有官方字稿优先还原，原景能读清就避免重复。见[题字设计](skills/caseboard-ppt/references/type-and-colour.md#没有官方主题字)。

从 v0.6.1 更新时请备份已有目录，用完整新版替换，单独保留自己的参考库。仓库现在采用四阶段按需读取，清单见[更新记录](CHANGELOG.md)。

**[下载安装包 caseboard-ppt.zip](https://github.com/pansunian/caseboard-ppt/releases/latest/download/caseboard-ppt.zip)** · [版本说明](https://github.com/pansunian/caseboard-ppt/releases) · [MIT License](LICENSE)

| 平台 | 安装入口 |
|---|---|
| [Codex](#codex-快速开始) | 用 skill-installer 安装仓库内的技能目录，或解压技能 ZIP |
| [Google Antigravity](#google-antigravity) | 解压到个人或项目技能目录 |
| [WorkBuddy](#workbuddy) | 在技能管理界面上传技能 ZIP 并启用 |
| [Claude Code](#claude-code) / [Claude](#claude-技能界面) | 复制完整目录或上传技能 ZIP |

手动安装请使用 Release 附件。GitHub 的 **Code → Download ZIP** 下载的是整个源码仓库。各平台的工具权限和模型由当前会话决定，实际验证范围见 [验证记录](docs/VALIDATION.md)。

## Codex 快速开始

### 1. 安装

在提供 `skill-installer` 的 Codex 会话中，直接发送：

```text
使用 $skill-installer 安装这个技能：
https://github.com/pansunian/caseboard-ppt/tree/main/skills/caseboard-ppt
```

也可以下载 `caseboard-ppt.zip`，将其中完整的 `caseboard-ppt` 文件夹解压到当前 Codex 配置的技能目录。上述安装器默认使用 `$CODEX_HOME/skills`，未自定义时为 `~/.codex/skills`。不要只复制 SKILL.md。更新已有安装时先备份，并保留自己的 `local-references/` 私有资料。

### 2. 调用

安装完成后，在下一条消息中输入下面的文字，并附上案例 PPT、照片或素材路径；`$caseboard-ppt` 是需要输入的技能名称，包含开头的 `$`：

```text
$caseboard-ppt
根据我提供的项目资料和评选要求，设计一页用于奖项评选的 Caseboard 案例板。突出创意、执行亮点和成果证据，保留原始照片、Logo 与准确数据。先给我完整图片稿，我确认后再做可编辑 PPT。
```

图片稿确认后继续：

```text
$caseboard-ppt
按刚才确认的图片稿制作可编辑 PPT。正文、数据和图注使用原生文字，照片与 Logo 分别保留为可替换图层。
```

若当前客户端尚未发现新技能，重新开启会话后再调用。需要的制作能力与验证范围见 [平台说明](skills/caseboard-ppt/references/platforms.md)和[验证记录](docs/VALIDATION.md)。

## 从素材到成稿

| 阶段 | 要解决的问题 |
|---|---|
| [核实与选图](skills/caseboard-ppt/references/01-facts-and-assets.md) | 确认项目身份、真实素材、时间地点和数字依据，区分官方题字与品牌标识。 |
| [构图试排](skills/caseboard-ppt/references/02-composition-and-ref.md) | 新稿用同批原件试不同读法，比较主视觉、文字、组照如何互相解释。 |
| [看图验收](skills/caseboard-ppt/references/03-typography-and-metrics.md) | 缩小看辨识度，展示尺寸看项目能否讲清，放大核对字形和真实细节。多个项目可做[跨案对照](skills/caseboard-ppt/references/multi-case-validation.md)。 |
| [可编辑 PPT](skills/caseboard-ppt/references/04-ppt-build-and-qa.md) | 按确认稿还原原生文字、数字和可替换图片。轮廓字与透明字稿单独保留，明确逐字编辑的限制。 |

## 没有参考图也能工作吗？

可以。根据本案原件确定最值得看的动作、物件或作品关系。按需查[照片选择](skills/caseboard-ppt/references/story-and-photos.md)、[视觉关系](skills/caseboard-ppt/references/visual-relations.md)或[数据表达](skills/caseboard-ppt/references/number-design.md)。包内示意用于诊断构图问题，不规定首稿的张数、位置和字号。

![构图机制示意](skills/caseboard-ppt/assets/mechanism-library/selected-preview.svg)

## 怎样使用自己的案例参考库

参考资料可选。建议把参考库放在技能目录和公开仓库之外，升级时可以继续使用同一份原件。无需上传全部资料，也不需要创建公共图床。

| 使用场景 | 建议提供的资料 |
|---|---|
| 单次项目 | 附 1–3 张有权使用的 JPG 或 PNG，逐张说明想借鉴的地方。把风格参考与本项目原始素材分开标注 |
| 大量案例 | 本地保留原始 PDF 和图片。另建 UTF-8 编码的 CSV 索引，列出相对文件名、页码、页内位置、标签和借鉴点。每次先检索索引，再打开候选页 |
| 换设备或智能体 | 将选中的预览图与一份简短说明放进独立 ZIP。客户端不支持解压时，直接附图片和说明。多案例同页时先确认整页都允许提供 |
| 仅限本地的客户项目 | 仅在允许的环境里查看。外部工具只接收获准的文字描述，客户名、原图和真实数据留在本地合成 |

下面是一份可复制的索引示例。页码从 1 开始，文件路径相对索引所在目录。

```csv
id,file,page,position,tags,borrow,avoid
R001,previews/R001.jpg,1,整页,运动摄影,沿跑道弧线引导阅读,不沿用品牌与数字
R002,collections/events.pdf,6,中,现场互动,借鉴手部动作与题字的位置关系,不复用人物和文案
```

给智能体的示例指令

> 请先读我提供的索引，从中找 2 张适合现场互动项目的参考，实际打开对应画面。仅借鉴主题字和人物动作的关系。案例中的照片、Logo 与数字全部使用本项目原件。若看不到参考文件，请说明，并按内置文字风格继续。

也可以在已安装的技能目录下创建 `local-references/index.md` 作为本地入口，在任务中明确指向它。公开包不含私人图库、客户照片、品牌 Logo 或商业字体。授权读取本地文件不代表允许上传到其他服务。原件、索引和精选包都应留在公开提交和 Release 之外。

## 其他平台安装

安装完整的 **skills/caseboard-ppt/** 文件夹或单目录技能 ZIP。下列说明覆盖安装和能力选择，仍需在实际客户端完成整页生图到 PPT 的验证。

### Google Antigravity

按 [Antigravity 技能文档](https://antigravity.google/docs/skills/)，将技能 ZIP 内的 `caseboard-ppt` 文件夹解压到个人目录 `~/.gemini/config/skills/` 或项目的 `.agents/skills/`。选一处即可，确保 `caseboard-ppt/SKILL.md` 没有多套一层。新开任务，明确要求使用 caseboard-ppt，引用已授权的工作区素材。参见 [内置图片工具说明](https://antigravity.google/blog/nano-banana-3/)。

### Claude Code

将该文件夹复制到项目 `.claude/skills/caseboard-ppt/` 或个人 `~/.claude/skills/caseboard-ppt/`。例如 macOS/Linux，在本仓库根目录执行：

```sh
mkdir -p "$HOME/.claude/skills"
cp -R skills/caseboard-ppt "$HOME/.claude/skills/"
```

仅适用于目标目录还不存在的首次安装。更新时先备份已有目录，再整体替换，避免旧文件混入。Windows 可用文件管理器复制到用户目录中的 `.claude/skills/`。在新会话中使用 `/caseboard-ppt` 或说明要制作案例板。

### Claude 技能界面

在支持自定义技能的界面进入 Customize → Skills，选择上传技能，上传发布包 `caseboard-ppt.zip` 并启用。确保会话允许所需文件与执行能力。ZIP 内容应为：

```text
caseboard-ppt.zip
└── caseboard-ppt/
    ├── SKILL.md
    ├── LICENSE
    ├── references/
    ├── scripts/
    ├── assets/
    └── ...
```

### WorkBuddy

在“专家·技能·连接器 → 技能 → 添加技能 → 上传技能”导入 `caseboard-ppt.zip`，启用后在对话中明确使用 caseboard-ppt。具体界面以客户端为准。

官方文档支持本地包上传；本仓库不承诺任意 GitHub URL 都能在所有版本中一句话安装。市场发布是另外的步骤。

## 在不同平台复用设计

按[平台能力](skills/caseboard-ppt/references/platforms.md)选用工具。可直接用原件分层合成，也可以在授权范围内探索构图和装饰。不得重绘现场、品牌标识或数据。交接确认稿时附上用到的原件、图层和确认记录。

跨平台首次试用可以给三个智能体同一份授权素材和下面的要求，分别检查实际结果。

> 使用 caseboard-ppt，将附件中的主图、两张执行照片、Logo 和核实数据设计为一页 16:10 的案例板。沿用原主题字，主图四角品牌必须完整，不能重绘现场。给出 1920×1200 的完整预览，说明实际用到的图片工具与原件核对结果，等我确认。

验收时先看整页能否讲清项目，再放大核对中文、数字、原图和品牌。随后可测试“仅替换标题，其他区域保持不变”。模型名称未披露时如实记录，不要求不同平台首次出图完全相同。

## 使用示例

> 使用 caseboard-ppt，把这两页活动案例合成一页。保留原始照片、Logo 和数据，先做 16:9 整页图片稿，我确认后再制作可编辑 PPT。

> 继续使用 caseboard-ppt。就按确认的设计稿做成 PPT，正文和数据要能修改，主题字可以单独做成透明 PNG；不要备注。

> 这几页不要套同一个版式。先核对素材，为每个案例选择合适的主视觉与证据组织，再逐页出图片稿。

## 可选工具与运行环境

方法本身不依赖 Python。包内辅助脚本仅在宿主支持执行时使用：

- `check_preview.py` 只读检查图片比例、精确像素和透明层。技术检查通过后仍需看图。
- `pptx_inventory.py`：Python 3.10+ 标准库，清点 PPTX 文字、媒体、对象和备注，支持原始媒体提取；不是视觉渲染器。
- `build_pptx.py`：Python 3.10+、python-pptx、Pillow，按已经设计好的图层计划生成一页原生文本/形状与独立位图。不会自动设计、生成 SVG 或渲染 PPT。
- `plan_lock.py`：锁定蓝本、计划和素材哈希，并核对独立的必选文字/图片清单；0.3.0 起基础构建器要求有效锁文件。
- `verify_pptx.py`：保存后比对文字、字体、对象几何、原始图片字节、裁切和备注，发现漏图、改字、移位等问题。
- `compare_renders.py`：生成并排、叠图与差异图，辅助人工验收，不计算美观分数。
- 复杂 SVG、图表、特殊效果可由宿主或适合的公开引擎实现。不要为了迁就基础脚本改变批准版式。

依赖和具体命令见 [平台能力说明](skills/caseboard-ppt/references/platforms.md)，图层结构见 [图层规范](skills/caseboard-ppt/references/04-ppt-build-and-qa.md)。不提供自动下载模型、上传客户素材或要求填写密钥的安装脚本。

## 稳定性边界

锁定的蓝本约束重构。各平台实际工具、字体和模型能力可能不同。脚本可以核对尺寸、编辑范围或图层，审美和信息表达需查看成稿。见[行为测试场景](docs/TEST_CASES.md)。

## 开发、打包与验证

```sh
python -m pip install -r requirements-dev.txt
python tools/validate_package.py
python -m unittest discover -s tests -v
python tools/build_release.py
```

生成 `dist/caseboard-ppt.zip`。打包仅包含 Skill 的发布文件，不包含项目素材、私人参考或测试输出。测试不调用生成 API、不上传素材、不修改已安装技能。

[验证记录与平台状态](docs/VALIDATION.md)明确区分本地工具测试、文档适配与真实客户端端到端测试。没有测试过的平台不会标为“已实测兼容”。

## License 与资源

原创指令、代码和构图示意使用 [MIT License](LICENSE)。见 [资源声明](THIRD_PARTY_NOTICES.md)。用户输入素材不因使用本 Skill 而转为开源资源；贡献者提交图片、字体或示例前必须说明可分发许可。

## English summary

A Codex-first Skill for designing award-entry Caseboards and editable project case-study presentations. Organize authentic project materials into a complete Caseboard that communicates the idea, execution and supported results. Follow supplied award specifications, approve the image blueprint, then reconstruct individual PowerPoint layers. Body text and metrics remain native text; custom lettering may remain transparent PNG or genuine SVG paths with explicit editing limits. Install the entire `skills/caseboard-ppt` folder and invoke `$caseboard-ppt` in Codex. Google Antigravity, Claude and WorkBuddy installation guidance is also included, but those clients have not been end-to-end tested. No proprietary runtime, commercial caseboard atlas, customer asset or font is bundled.

Installation references: [Codex skill installer](https://github.com/openai/skills/tree/main/skills/.system/skill-installer), [Agent Skills](https://agentskills.io/specification), [Claude Code](https://code.claude.com/docs/en/skills), [Claude ZIP upload](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills), [WorkBuddy](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market). See the platform guide for image capabilities and the validation log for test scope.
