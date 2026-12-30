# 安装和使用 Caseboard PPT

[下载 caseboard-ppt.zip](https://github.com/pansunian/caseboard-ppt/releases/latest/download/caseboard-ppt.zip) · [返回首页](../README.md) · [查看各版本](https://github.com/pansunian/caseboard-ppt/releases)

手动安装请下载 Release 中的 **caseboard-ppt.zip**。GitHub 的「Code → Download ZIP」包含整个源码仓库。安装后，技能目录里应能直接找到 `caseboard-ppt/SKILL.md`，旁边还有 `references/`、`scripts/` 和 `assets/`。

## 选择你的智能体

### Codex

可以把下面这段话发给装有 [skill-installer](https://github.com/openai/skills/tree/main/skills/.system/skill-installer) 的 Codex。

```text
请用 $skill-installer 安装这个 Skill
https://github.com/pansunian/caseboard-ppt/tree/main/skills/caseboard-ppt
```

也可以解压安装包，把完整的 `caseboard-ppt` 文件夹放进 `$CODEX_HOME/skills/`，通常是 `~/.codex/skills/`。重新启动 Codex 后，输入 `$caseboard-ppt` 并附上资料。

### Google Antigravity

解压安装包，把 `caseboard-ppt` 文件夹放到个人技能目录 `~/.gemini/config/skills/`，或当前项目的 `.agents/skills/`。选一处即可。在新任务里写「使用 caseboard-ppt」，并指明可读取的文件。详见 [Antigravity 技能文档](https://antigravity.google/docs/skills/)。

### WorkBuddy

打开技能管理，选择「添加技能 → 上传技能」，导入下载的 ZIP。新建对话，附上资料并指定使用 `caseboard-ppt`。入口以客户端为准，详见 [WorkBuddy 技能文档](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)。

### Claude Code 和 Claude

[Claude Code](https://code.claude.com/docs/en/skills) 用户可将解压得到的文件夹放到 `~/.claude/skills/` 或项目的 `.claude/skills/`。在提供自定义技能上传功能的 [Claude](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills) 中，上传完整技能 ZIP 并启用。

## 确认安装

打开新会话，发送以下请求。把「附件」换成你实际授权使用的素材。

> 使用 caseboard-ppt。先告诉我当前加载的技能版本，再看附件里的项目照片。哪张最适合做主图？请说出画面里的具体理由，先不要出图。

如果版本不对，请让智能体核对实际读取的 `SKILL.md` 路径。多个平台可能共用同一目录，更新前先检查是否为符号链接。备份自己的修改和私人资料，再用新版完整目录替换旧版。使用上传方式安装的客户端通常需要重新导入。

## 使用自己的参考库

没有风格参考也可直接设计。项目照片、官方字稿和真实数据仍需来自可核实的资料。

- **偶尔参考一张图**。把它和本项目原件分开标注，说明希望借鉴的地方，例如图注怎样指向操作细节。
- **有一批图片或 PDF**。建议将原件保存在技能目录和公开仓库之外。给出允许访问的路径，或在本机的 `local-references/index.md` 中记录文件、页码与借鉴点。可用下方索引示例。
- **客户资料仅限本地**。明确限制，在符合要求的环境里处理。不要将原件、索引、密钥或客户数据提交到公开仓库。公开安装包只附参考库使用说明。

```csv
file,page,position,borrow
collections/events.pdf,6,右侧,文字如何避开人物视线
previews/packaging.jpg,1,整页,不同包装如何保持可比的大小
```

> 请在授权范围内按索引打开对应原图或 PDF 页，只借鉴文字与画面的关系。照片、品牌和数字全部用本项目资料。若无法打开参考，说明限制并继续用项目原件设计。

## 运行环境

安装 Skill 提供设计规范和可选的辅助脚本。能否打开网页、读取文件、生成图片、制作 PPT 和渲染成稿，取决于当前会话的工具与授权。没有生图工具时，可以在支持排版合成的环境中用原件完成设计。没有 PPT 渲染器时只能交代已完成的结构检查。

使用自带 Python 工具时需要 Python 3.10 或更高版本，依赖与命令见[平台能力说明](../skills/caseboard-ppt/references/platforms.md)。技能不附带商业字体、Office 或模型服务。不同机器使用的字体可能影响文字换行。交接时请同时保留确认稿、原始素材和可用的字体信息。

[查看实际验证范围](VALIDATION.md) · [开始第一个案例](../README.md#第一次使用)
