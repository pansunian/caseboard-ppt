# Caseboard PPT

**把一份结案 PPT、一组项目照片或一篇公开案例，做成一张讲清创意、执行和效果的营销案例板。**

[下载最新版安装包](https://github.com/pansunian/caseboard-ppt/releases/latest/download/caseboard-ppt.zip) · [安装指南](docs/INSTALL.md) · [使用示例](#第一次使用) · [更新记录](CHANGELOG.md)

做提案、报奖或整理公司案例库时，你可能只剩一页篇幅，却有几十张现场照片、几页执行说明和一张数据表。哪张图能让客户一眼看懂这个项目？哪些数字能证明它做到了什么？

**Caseboard PPT** 帮你从原始资料里挑出能回答这些问题的画面和事实，提炼文案，设计主题字与版式，先交付一张完整的高清图片。需要继续改数字、换照片或放进提案时，再按确认稿制作可编辑的 PowerPoint。

## 第一次使用

[安装 caseboard-ppt](docs/INSTALL.md) 后，附上现有资料，直接告诉智能体这页要给谁看。无需先整理成模板，也无需准备私人参考库。

> 使用 caseboard-ppt，把附件里的结案 PPT 整理成一张给潜在客户看的案例板。重点让客户看懂现场的人怎么参与、品牌做了什么。沿用项目原有的主题字，数据只用附件里能核实的。先给我看完整设计图。

默认交付 **1920 × 1080 的横版 PNG**。有奖项尺寸、必须出现的照片或品牌规范，随资料一起说明。你也可以从下面任意一种需求开始。

| 手上有什么 | 可以这样说 |
|---|---|
| 一篇公开案例 | 根据这个链接设计一页评奖案例板。请核对活动时间、地点和数据出处。没有披露的效果不要推算。 |
| 一组照片和品牌素材 | 从原图里选最能解释创意的画面。项目没有官方主题字，请用准确的项目名设计标题，保留原版 Logo。 |
| 几个待入库的项目 | 每个项目各做一页，保持公司要求的品牌标识和尺寸。完成后并排检查，看看每页能否讲清各自的亮点。 |
| 一张已有设计稿 | 先评图，指出看不懂或容易误解的地方。暂时不要改图。 |

## 同样是一页，为什么会有不同的设计？

**[闲鱼为村BA加座](https://www.adquan.com/article/341169)** 的球场全景能让人看到现场有多热闹。换成一个坐在人形梯椅上看球的孩子，连椅牌上的闲鱼用户昵称都能读到，观众就知道这些座位从哪里来。女王椅、儿童椅和竹椅并排出现，更容易比较。比赛场次和微博话题阅读量分别交代，避免把线上传播误读为现场人数。

**[纯悦城市走走瓶](https://www.adquan.com/article/348471)** 要让人看到同一瓶水怎样讲出不同城市的故事。把系列瓶身放在一起，水路、胡同和茶楼之间的变化一目了然。再用扫码页面、地铁广告和骑行照片说明人们如何参与。这里的「29 座城市」指包装设计范围，销量和扫码成效需要另外的依据。

这两次公开素材试作都没有使用私人参考库。你可以在上面的链接查看项目原始资料。第三方项目图片和试作没有打进安装包。

## 确认设计后，PPT 里能改什么？

> 按我确认的这张图做成一页可编辑 PPT。保留照片裁切和文字位置。请把保存后的页面渲染出来，与设计图对照，并说明哪些内容能逐字修改。

| 页面内容 | 编辑方式 |
|---|---|
| 正文、数字、单位、图注 | 使用原生文本框，可改文字、颜色和字号 |
| 照片、截图、独立 Logo | 分别替换、移动或调整裁切 |
| 主题字 | 可用字体还原的标题保留文本。轮廓字或透明字稿可替换和缩放，无法直接逐字修改。照片里的招牌随原片保留 |
| 色块、线条等 | 可还原为原生形状的部分可改位置和颜色 |

一个 Skill 就能完成从设计到制作的四个阶段。只要图片时，交图后就停止。制作 PPT 需要当前智能体能够写入演示文件。缺少字体或渲染工具时，会说明哪些效果还没有验证。不同平台的实际能力见[安装与环境说明](docs/INSTALL.md)。

## 哪些资料最有帮助？

- **项目原件**。原始照片、主视觉、官方主题字、Logo 和品牌规范。还没选好主图时，可以直接提供整组照片。
- **可核对的事实**。活动时间与地点、实际做法、数据来源和统计范围。缺少成效数据时，可以把执行过程和真实产出讲清楚。
- **可选的风格参考**。可以只说喜欢某张图的题字、留白或照片关系。涉及客户保密信息时，请说明哪些资料只允许在本地使用。[如何使用自己的参考库](docs/INSTALL.md#使用自己的参考库)

## 深入了解

[核实与选图](skills/caseboard-ppt/references/01-facts-and-assets.md) · [构图试排](skills/caseboard-ppt/references/02-composition-and-ref.md) · [文字与视觉验收](skills/caseboard-ppt/references/03-typography-and-metrics.md) · [可编辑 PPT 重构](skills/caseboard-ppt/references/04-ppt-build-and-qa.md)

<details>
<summary>查看内置构图示意</summary>

这些图用于讨论画面关系。实际设计以项目原件和阅读需要为准。

![构图关系示意](skills/caseboard-ppt/assets/mechanism-library/selected-preview.svg)

</details>

<details>
<summary>开发、打包与验证</summary>

在源码仓库根目录使用 Python 3.10 或更高版本运行以下命令。

```sh
python -m pip install -r requirements-dev.txt
python tools/validate_package.py
python -m unittest discover -s tests -v
python tools/build_release.py
```

生成 `dist/caseboard-ppt.zip` 和 `dist/manifest.json`。文件检查和自动化测试不评价审美。见[行为测试场景](docs/TEST_CASES.md)与[验证记录](docs/VALIDATION.md)。

</details>

## English

Caseboard PPT turns a project deck, original photographs or a public campaign story into a single visual case study for a pitch, award entry or portfolio. Review the image first. If you need PowerPoint, the same skill rebuilds the approved design with editable copy, metrics and replaceable images. Custom lettering may remain a separate graphic. No private reference library is required.

[Download the skill](https://github.com/pansunian/caseboard-ppt/releases/latest/download/caseboard-ppt.zip) · [Installation](docs/INSTALL.md) · [MIT License](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md)
