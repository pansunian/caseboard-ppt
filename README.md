# caseboard-ppt

**从真实项目素材到评奖案例板，再到可编辑的 PowerPoint。**

用项目照片、品牌素材、主题文字和成果数据，设计一张能讲清创意、执行与效果的案例板。先用智能体的 AI 图片能力设计整页预览，等待用户回复确认该图片，再忠实重构成文字可修改、图片可替换的 PPT。

- **奖项评选 Caseboard**：根据提供的奖项要求与项目素材，梳理项目背景、创意主张、执行亮点和成效证据，设计有清晰视觉重点的案例板。
- **项目案例 PPT**：用于项目介绍、品牌提案、活动复盘和案例展示，支持把多页素材整合成单页案例；正文、数据、图注可编辑，照片与 Logo 可分别替换。

有指定的参赛尺寸、比例和内容要求时，以评选要求为准；常规画布默认横版 16:9，设计前可选择 16:10 或自定义比例。已有尺寸约定时直接沿用。

## v0.6.1 更新

- **没有参考图也能开始。** [8 组文字风格描述](skills/caseboard-ppt/references/visual-language.md) 讲解如何根据现场光线、人物动作、标题字形与信息密度构图，附两种校园音乐场景的示例。
- **跨平台沿用同一份设计稿。** [图片设计流程](skills/caseboard-ppt/references/image-design.md) 说明如何处理多图参考、单图参考、仅文生图及无生图能力四种情况。交接时保留原件和已确认版本。
- **送审前检查文件。** 新增离线脚本 `check_preview.py`，可检查画布比例、指定像素尺寸和透明 PNG。设计仍需看图验收。

这是独立的 Agent Skill，不依赖其他 Skill 或指定品牌的生图 API；文件读取、图片设计、代码执行和 PPT 渲染能力由宿主环境提供。当前版本 **0.6.1**，采用 MIT 开源许可。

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

## 设计思路

```text
整理真实素材 → AI 图片能力设计整页预览 → 用户回复确认图片 → 忠实重构可编辑 PPT → 保存后对照验收
```

先从 Caseboard 的创意、执行与成果叙事出发，以平面设计的方式组织完整画面。不会直接将整页截图当作最终 PPT，也不会为了让代码容易实现而换成普通模板。

- 正文、数据和图注使用 PPT 原生文本。
- 每张照片、Logo、图标分别作为可替换对象。
- 主题字优先沿用活动物料或主视觉的字型；常规文字以思源黑体为主。特殊主题字保留透明 PNG；适合矢量化时可用 SVG 路径。
- PNG/SVG 不冒称可逐字编辑。导入 SVG 也不自动等于原生 PPT 路径。
- 只允许生成设计字、装饰和背景；真实项目证据在图片确认前就要替回原始素材。
- 指定局部修改时保留其余画面，按用户选定底稿修订。
- 合入已有案例集时保留原页面和可编辑图层，检查分类、页序、母版继承与新增页的实际渲染。

## 没有参考图也能工作吗？

可以。缺少视觉参考时，技能会先看项目素材，再用 [八组文字描述和校园音乐示例](skills/caseboard-ppt/references/visual-language.md) 指导首稿。比如同样是校园音乐活动，有舞台全景时可以把主题字放在灯束间的暗场，只有几张竖照时则从一次真实的参与动作展开，串起报名、到场和反馈。文字描述传达用光、字形、层次与证据安排，不能保证复现某张参考图。

包内还包含独立的构图决策规则和原创结构示意，支持摄影、主题字、装置动作、编辑式证据、路径、中心概念等机制。它们指导主次与阅读关系，不规定每页套同一坐标模板。

![构图机制节选；非真实案例与固定模板](skills/caseboard-ppt/assets/mechanism-library/selected-preview.svg)

内置两层参考：[14 类主体卡](skills/caseboard-ppt/references/layout-library.md)识别人物、产品、载具、舞台、人群、路线等素材；[32 种构图机制](skills/caseboard-ppt/references/mechanism-library.md)比较摄影、字图、物件、动作、空间、编辑、数据与概念的画面关系。每张独立卡片均为 16:9，附适用条件、主题行为、证据组织与失败边界。14 类不是全部版式，32 种机制也不等于 32 个固定模板。

这些卡片不进入默认首稿流程；用户要求参考或初稿出现具体问题时，才按需查看。使用时检查真实素材条件，以及主视觉重心、标题行为、证据组织、数据位置和留白是否合适。不会随机轮换卡片，也不会把 14×32 宣称为 448 种成品版式。占位图的统一配色用于阅读结构，不是成稿必须使用的风格。

素材同时按“画面主体＋叙事作用＋可信范围”分类，而非看到明星就套人物模板。[证据规范](skills/caseboard-ppt/references/evidence-design.md)要求每个核心数据有来源和范围，并区分数值凭据、执行佐证与氛围图片。例如人群照片展示规模感，不能自动证明精确到场人数。

用户提供参考图时会优先结合具体素材借鉴，并记录借鉴机制。没有历史商业参考图也不阻断流程；但这些方法不能保证自动复刻某个未提供的审美标准。想贴近某种风格时，提供 1–3 张有针对性的参考会更准确。

字体默认优先思源黑体；客户要求宋体风格时优先思源宋体，客户品牌规范优先。主题艺术字保留独立设计空间，安装与渲染时需核实实际可用字体。详见 [字体选择](skills/caseboard-ppt/references/art-direction.md#字体选择)。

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

执行 [图片设计与验收](skills/caseboard-ppt/references/image-design.md) 时，使用当前账户能调用的工具。可带参考图就逐张标注用途。仅能文生图时，用不含敏感信息的简报研究构图，再本地合入原始照片、Logo 和准确文字。缺少生图工具时，先明确替代方式。交接已确认稿时一并提供原件、图层与确认记录，避免重新生成导致构图漂移。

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

依赖和具体命令见 [平台能力说明](skills/caseboard-ppt/references/platforms.md)，图层结构见 [图层规范](skills/caseboard-ppt/references/layering.md)。不提供自动下载模型、上传客户素材或要求填写密钥的安装脚本。

## 稳定性边界

0.3.3 增加完整原图保护及保存后的文字框、图片遮罩检查，关闭文字自动缩放。用户否决构图会记录在项目或私有偏好中；审美审核与技术审核分开，不以脚本通过代替图片稿确认。


默认不读取构图库、不选机制编号、不比较备选模板。构图库仅在用户要求或图片初稿出现具体问题时按需参考；确认后冻结坐标、裁切、换行、字体与资产。参见 [稳定制作与复现](skills/caseboard-ppt/references/reproducible-workflow.md)。这能约束重构，不意味着不同模型一定做出相同创意。

0.3.0 已用一份真实的两页案例资料测试单页重构：14 张照片全部保留，38 个独立对象，两次构建的对象/媒体一致，同一环境下两次渲染像素一致。测试发现并修复了东亚字体声明、渲染环境中文字体发现及大数字中西文间距问题。图片稿与 PPT 仍存在渲染抗锯齿等差异；未宣称跨模型审美稳定或跨客户端验证通过。真实客户素材和测试输出不进入公开包。

## 开发、打包与验证

```sh
python -m pip install -r requirements-dev.txt
python tools/generate_layout_library.py
python tools/generate_mechanism_library.py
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
