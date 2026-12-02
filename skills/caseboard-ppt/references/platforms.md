# 平台能力与实现路线

本包不依赖另一个 Skill，也不自带语言模型、图像生成服务、Office、字体或演示文稿引擎。遵从宿主的权限、工具要求和数据政策。安装本包不会自动获得额外 API 权限。

## 按能力检查，不按工具名称假定

| 能力 | 可用实现举例 | 缺少时的处理 |
|---|---|---|
| 文件/图片读取 | 宿主附件、文件工具、图像查看器 | 先定位当前可访问素材；必要时请用户提供文件 |
| 整页 Caseboard 设计 | 优先使用智能体的图像生成/编辑能力设计整页，再用原始素材合成真实证据 | 说明图片能力缺失，请用户选择提供设计图或使用素材合成；不静默跳过图片阶段 |
| 分层 PPT | 宿主演示文稿工具、python-pptx、PptxGenJS | 完成蓝本与图层记录并说明制作能力缺失 |
| 保存后渲染 | PowerPoint、LibreOffice 或宿主真实 PPTX 渲染器 | 可做结构检查，但不得宣称视觉验收通过 |
| 主题字矢量化 | 可用矢量编辑器、合法字体轮廓化/描摹工具 | 保留透明 PNG，不伪装 SVG |

只有在任务和授权允许时安装依赖；不能要求用户将密钥写入聊天、Skill 文件或仓库。图片上传外部服务前遵从该任务的数据限制，不将用户案例上传到公共站点作临时托管。

## Codex 为主，兼顾其他平台

- Codex：本 Skill 的主要开发与使用环境。安装后通过 `$caseboard-ppt` 调用；`agents/openai.yaml` 提供发现与 UI 元数据。使用当前会话实际提供的文件、图片、执行和演示文稿能力；若宿主规定某套实现，应遵守。
- Claude Code：使用其实际可用的文件、图像查看与执行能力。技能目录中所有相对路径均以本 Skill 根目录为基准；不要假设工作目录就是技能目录。
- Claude 技能界面：按该会话暴露的工具工作。能导入 ZIP 不代表能安装系统软件或调用任意生图 API。
- WorkBuddy：通过技能包载入后先确认文件与执行工具。桌面版、云环境或移动端的文件与程序能力可能不同；不要使用 Codex 专用工具名称作为必须步骤。

Claude 与 WorkBuddy 目前提供安装和能力适配说明，尚未完成客户端端到端实测。Codex 专用工具不是其他平台的运行依赖。

## 公开的基础制作路线

环境已有适用工具时无需另装。以下是可选、公开的 Python 路线，需 Python 3.10+：

```sh
python -m venv .venv
# 使用该虚拟环境的 Python，Windows 为 .venv\Scripts\python.exe
.venv/bin/python -m pip install -r /path/to/caseboard-ppt/requirements.txt
.venv/bin/python /path/to/caseboard-ppt/scripts/plan_lock.py ./layer-plan.json
.venv/bin/python /path/to/caseboard-ppt/scripts/build_pptx.py ./layer-plan.json ./caseboard.pptx
.venv/bin/python /path/to/caseboard-ppt/scripts/verify_pptx.py ./layer-plan.json ./caseboard.pptx
```

将 `/path/to/caseboard-ppt` 替换为实际安装目录。构建脚本只支持图层规范中明确列出的基础对象；它不会自动设计页面、生成主题字或渲染 PPT。复杂形状、SVG、图表等使用宿主能力或支持它们的公开引擎。

PptxGenJS 路线可在项目目录安装 `pptxgenjs`，使用 addText/addImage/addShape 等对象按蓝本重构；SVG 支持需在目标软件验证，不复制未经核实的 API 示例。参考其官方文档。python-pptx 也不提供 PowerPoint 渲染器。

## 渲染与字体

有 LibreOffice 和 PDF 转图片工具时，可在内部工作目录将保存后的 PPT 转为 PDF，再输出图像作对照。此 PDF 是内部验收中间文件，不等于自动向用户交付 PDF。不同 Office 渲染器可能有字体、SVG、透明度差异，记录实际使用的软件。

字体必须实际安装且可合法使用。基础脚本不能验证字体是否存在；运行成功也不证明目标机没有替换字体。需要高度还原的设计字可使用透明图片或矢量轮廓，但正文应保留文本。不得未经许可打包商业字体。

中文必须同时检查 OOXML 的东亚字体声明和渲染器可见的字体。系统能显示中文不代表隔离的 LibreOffice/容器能找到该字体。使用 fontconfig 的环境，可通过 `fc-match` 与实际渲染配置核实；需要配置时使用工作目录内的 fonts.conf 和缓存，不修改系统字体或把私有字体打进公开包。出现“数字正常、汉字消失”时先检查字体发现与 CJK 字形支持，不能删除中文或改为图片掩盖问题。

SVG 基线与 PPT 文本框顶部不是同一坐标，需在首次渲染后校准。中西文混排可能出现自动间距；大数字需要精确控制时，可把前缀、数字、单位拆成相邻原生文本层并共同命名，仍逐字可编辑。记录这个实现差异，不凭感觉修改整页版式。

## 工具范围

- `scripts/pptx_inventory.py`：Python 标准库；读取 PPTX 包、提取原始媒体、列出正文/对象/图片关系和备注项。不是完整 OOXML 解析器、不是渲染器，不计算组变换后的全局坐标，不保证覆盖图表、SmartArt 或背景中的全部视觉对象。
- `scripts/build_pptx.py`：需要 requirements.txt 中的 python-pptx/Pillow；构建一页基础对象，不导入复杂旧页，不替代图像设计或视觉验收。
- `scripts/plan_lock.py`：绑定蓝本、图层计划、图片和可选内容清单；防止重构误用旧稿或漏掉指定内容，不验证授权真实性。
- `scripts/verify_pptx.py`：对保存后的单页基础输出检查对象、文字、图片字节/裁切和备注；不判断美观、不替代真实渲染。
- `scripts/compare_renders.py`：以 Pillow 生成并排、叠图、差异图与诊断数值，不以数值自动认定视觉通过。

## 官方资料（发布前核对：2026-11-30）

- [Claude Code Skills](https://code.claude.com/docs/en/skills)
- [Claude 自定义技能](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
- [WorkBuddy 技能上传](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)
- [python-pptx](https://python-pptx.readthedocs.io/en/latest/)
- [PptxGenJS](https://gitbrent.github.io/PptxGenJS/docs/quick-start/)
- [PptxGenJS 图片与 SVG](https://gitbrent.github.io/PptxGenJS/docs/api-images/)

这些资料证明相应安装/工具路线存在，不代表本包已在每个客户端运行测试。
