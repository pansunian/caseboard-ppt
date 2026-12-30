# Changelog

## 0.17.2

- 重写项目首页和智能体内的技能简介，说明可以提交哪些资料、何时交付设计图，以及 PPT 中各类元素的可编辑范围。
- 增加[安装与使用指南](docs/INSTALL.md)，集中说明各平台安装、更新和自有参考库的使用方法。
- 本次调整介绍和调用提示，沿用 0.17.1 的四阶段设计规范与制作脚本。

## 0.17.1

- Organize copy by what each statement explains. Check scope when moving text near a detail or a single event.
- Compare supporting images by their contribution. Keep comparable viewpoints when they reveal different works or stages.
- Design a title from the actual name and project cues when official lettering is absent. Distinguish original lettering, faithful reproduction and provisional text.
- Bring the four-stage workflow, on-demand design guides, editable reconstruction helpers and synthetic regression tests into the public repository following 0.6.1. Replace the older reference set when upgrading. Keep private libraries separate.

## 0.6.1

- Provide eight text-only art direction examples and two treatments of the same brief for first drafts without reference images.
- Separate the internal brief from the authorized prompt sent to an image tool.

## 0.6.0

- Add Codex, Google Antigravity and WorkBuddy image workflows with shared evidence, readability and approval checks.
- Adapt the brief to multi-image, single-image, text-only generation and unavailable generation. Preserve approved artwork across handoffs.
- Add an optional offline preview check for canvas dimensions, orientation and PNG transparency.

## 0.5.4

- Define the image output as a Caseboard explaining idea, execution and evidenced results; default to landscape 16:9 with other ratios selectable before design.
- Prefer lettering from original project artwork; use Source Han Sans for regular text unless the client specifies otherwise.
- Lock the selected base image and affected region for local revisions; check that unrelated content remains unchanged.
- Require authentic photo/logo replacement before image approval, with a corrected preview when replacement changes the composition.
- Add a focused insertion workflow for existing collections: identify the intended file, keep an internal recovery copy, preserve original pages and editable objects, check inherited styles and render the inserted page.
- Includes previously local 0.5.2–0.5.3 guidance. Reconstruction scripts are unchanged.

## 0.5.1

- Make AI image design and user confirmation the default workflow before editable PPT reconstruction. A generic request to make a PPT is not approval of an unseen image.
- Remove mandatory composition-library reading, mechanism selection and alternative-rejection records from the first-draft path. Keep libraries as opt-in, problem-specific references.
- Align all related references and the discovery prompt with this workflow. Preserve original photographic evidence and approved design fidelity.
- Add focused checks for transparency, cutout edges, perspective, label layering and layout drift after master cleanup.
- Reconstruction scripts and synthetic fixtures are unchanged.


## 0.4.1

- Clarify the primary purpose: award-entry Caseboard design, also usable for editable project case-study PPTs.
- Put Codex first in installation, invocation examples and platform guidance; retain Claude/WorkBuddy guidance with its actual validation limits.
- Prioritize supplied award dimensions and required content over default slide specifications.
- Update public descriptions and discovery metadata. Reconstruction scripts are unchanged.

## 0.4.0

First public release of the standalone `caseboard-ppt` skill.

- Poster-first workflow: compose authentic materials into a complete image, confirm the blueprint, then reconstruct editable PowerPoint layers.
- 14 subject categories and 32 original composition mechanism cards, with conditions, evidence organization and failure boundaries.
- Blueprint and asset locking, full-frame photo protection, native text reconstruction and saved-PPTX verification helpers.
- Source Han Sans as the default font preference; Source Han Serif when a Song-style font is requested.
- Codex-first installation and invocation instructions, with additional installation guidance for Claude and WorkBuddy.
- MIT-licensed instructions, code and original diagrams. Commercial reference images, customer assets, logos and fonts are excluded.

Local helper tests pass. Claude/WorkBuddy end-to-end client compatibility and cross-model visual consistency have not been established; see `docs/VALIDATION.md`.
