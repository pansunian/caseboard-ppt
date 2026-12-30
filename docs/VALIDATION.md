# Validation status — 0.17.2

## 0.17.2 scope

This documentation and discovery update changes the entry description, the Codex interface text and user guides. The four stage guides and production scripts are unchanged. Package checks cover file contents and metadata. They do not establish model routing accuracy or new platform compatibility.

## 0.17.1 scope

The design changes follow a two-project image-only trial of the 0.17.0 public package. Local comparisons revisited photo emphasis, paragraph placement and title styling on the same material. A separate text-only walkthrough compared two exhibition briefs. These are limited checks of design decisions. The images, third-party photographs and private libraries are excluded from distribution.

All 66 local Python tests passed under Python 3.12 using synthetic fixtures and public package resources. They cover helper behavior and public packaging. No new cross-client end-to-end design or PowerPoint visual certification is claimed. Entries below apply to their respective releases.

## 0.6.1 checks — 2026-12-28

- The public package contains standalone art direction prose, no customer gallery or gallery index. The first-draft route needs project inputs but no private reference directory.
- Independent scenario review of 0.6.0 identified a confidentiality ambiguity. The image workflow now explicitly limits outgoing prompts to authorized information, including titles and metrics.
- The same 31 local helper tests and both package validators pass. Text-based design guidance does not establish visual equivalence between different models.

## 0.6.0 checks — 2026-12-28

- Added capability selection and image review instructions for Codex, Google Antigravity and WorkBuddy. Reviewed scenarios involving private assets with text-to-image only, an approved cross-platform handoff without a generation quota, and unrelated edits during a title revision.
- The Python 3.12 test suite passed locally (31 tests, including 7 new preview checks). Checked CLI outcomes for valid dimensions, conflicting dimensions and invalid ratio syntax. Both package validators passed and the ZIP was checked after extraction.
- The helper only reads image properties. Neither native image generation nor complete client workflows were benchmarked. Art direction, original media fidelity and final PPT rendering require visual review in the intended environment. Historical validation below applies to the versions indicated.

## 0.5.4 checks — 2026-12-02

- Reviewed local-revision scenarios: a user-selected earlier image remains the base; only the requested region changes; replacing generated evidence with originals happens before approval; a material composition change requires showing the corrected preview.
- Reviewed collection-insertion scope: identify the final file using delivery history and contents, retain an internal recovery copy, preserve existing pages and editable layers, verify inherited styles and the inserted page after saving. No private path or customer-specific layout is imposed on other users.
- Skill-creator format validation and repository metadata/link/privacy validation passed. Existing helper regression suite: 24/24 passed. Version 0.5.4 installation ZIP built successfully; private references and client material excluded.
- A local real-case insertion preserved 91 existing slide XML parts, retained a single master, and visually checked the inserted layered page rendered from the resulting 92-page file. This is a scoped insertion check, not a fresh visual review of all 92 pages or PowerPoint UI editing test.
- Documentation and discovery metadata changed; reconstruction code and reference artwork are unchanged. These checks do not establish cross-model aesthetics or Claude/WorkBuddy end-to-end compatibility.

## 0.5.1 checks — 2026-12-01

- Self-review followed the default reading path through SKILL.md and related references. Mandatory atlas browsing, mechanism IDs and alternative-rejection records were removed; optional library entries no longer route agents back into a mandatory selection sequence.
- Manual scenario review: a new editable-PPT request starts with AI image design and waits for preview confirmation; requested image revisions stay in the image stage; approval of a displayed version proceeds without asking again; explicit waiver permits direct work; unavailable image capability is disclosed with a choice of fallback; an explicit request to use composition references permits targeted reading. This is a document-level behavioral review, not an independent agent or image-generation benchmark.
- Local skill-creator validator: passed. Repository metadata/link/privacy validation: passed. Existing helper regression suite: 24/24 passed. Release ZIP built and checked for private references and customer material.
- Only workflow documentation and metadata changed. Reconstruction code and reference artwork are unchanged. These checks do not establish improved aesthetic quality, cross-model adherence, or PowerPoint UI compatibility. Remote CI status is reported separately after pushing.

Version 0.4.1 updates positioning, Codex-first instructions and discovery metadata. The reconstruction scripts and reference diagrams are unchanged; the dated technical checks below identify the versions they exercised.

Version 0.3.2 adds full-frame source-photo protection and a separate art-direction review. Earlier reconstruction/render results below remain the 0.3.0 baseline.

Checked 2026-11-30. Version 0.4.0 is publicly released; these checks are not official certification or a guarantee of aesthetic consistency.

| Check | Status | Scope |
|---|---|---|
| Metadata and package links | Passed locally | YAML, folder/name, self-contained links, private-path hygiene, license and optional Codex metadata |
| Local skill-creator validator | Passed locally | Basic skill format only |
| Helper regression tests | 24 passed | Native text/media/crops, overwrite and unsafe input handling, lock invalidation, required-content omission, saved-file mutation detection, repeat build, render-comparison diagnostics and CJK script-font declarations |
| Original placeholder libraries | Inspected locally | 14 subject cards plus 32 mechanism cards; four new mechanism overviews rendered and viewed; no third-party case imagery |
| Real-case reconstruction | Completed locally | Two source slides consolidated into an existing poster composition; 14 authentic photos, independent original-logo derivative and title artwork; 38 objects: 21 native text objects and 17 pictures including a separate alpha mask |
| Real-case content checks | Passed locally | All required text fragments found after saved PPTX was rendered to an internal PDF; photo bytes and crops checked; no speaker notes; source file unchanged |
| Same-input repetition | Passed locally | Two builds from one locked plan have identical object/media inventories; two LibreOffice renders have identical pixels in the same environment |
| Poster vs saved PPTX | Visually reviewed locally | Side-by-side and overlay review; corrected missing CJK glyphs, baseline offsets and mixed-script data spacing; antialiasing/resampling differences remain, no pixel-perfect claim |
| Codex | Primary development and use environment | Real-case material inspection, poster iteration, helper execution and local LibreOffice rendering; not a claim of PowerPoint UI testing |
| Claude / WorkBuddy clients | Not client-tested | Installation guidance adapted; no claim of end-to-end client compatibility |
| Windows/Linux CI | Passed on GitHub | Windows and Ubuntu, Python 3.10 and 3.12; metadata validation, all 24 helper tests and package build |
| Cross-model art direction | Not established | This test reused a prior complete poster composition; it is not an independent model test of selecting/designing unseen cases |
| PowerPoint UI editing | Not performed | Native object structure checked programmatically; saved output rendered with LibreOffice, not opened and edited in PowerPoint |

Local helper environment: Python 3.12, python-pptx 1.0.2, Pillow 13.0.0, PyYAML for package checks. Actual-case rendering used LibreOfficeDev 26.8.0.0.alpha0, explicit fontconfig directories, Hiragino Sans GB and Arial available on the test machine. No fonts are bundled.

The real-case test exposed a material issue missed by synthetic Latin-only fixtures: Chinese text was present in OOXML but disappeared in a renderer without CJK font discovery. The builder now writes Latin, East Asian and complex-script typefaces, and the workflow requires verifying actual glyph visibility in saved-file renders. Script tests check declarations, not the presence of fonts on a user's machine.

The case has a dense 14-photo evidence sequence. Small supporting photos serve execution context and are not evidence that every detail is readable on a distant projector. This is a fidelity/control test, not a general design-quality benchmark.

Customer files, case copy, font configuration, poster, PPTX, internal PDFs and comparison reports remain in the maintainer's private build directory. Public tests use synthetic assets only. No remote model/API calls are required by the regression suite. See TEST_CASES.md for further actual-agent evaluations.

## New-case failure and correction

An unseen two-slide activation case passed object and render checks but the user rejected its repeated title/photo/three-column layout. A revised poster then cropped embedded logos while fitting evidence photos to fixed boxes. These are workflow failures, not a successful aesthetic benchmark.

Added five regression tests: implicit/explicit crop rejection, contain roundtrip with original bytes and zero crop, matching-ratio cover, canvas clipping including rotation, and original-hash/boolean requirements. All 21 tests passed locally. Against the actual seven evidence photos, all seven previous cover placements were rejected by the geometric protection check and all seven corrected contain placements passed. This verifies geometry only, not logo recognition or approval of the new design.

Client-specific layout rejection stays in private user/project records. The public package teaches honoring explicit rejections without imposing one user's banned layout on every user. No private images or campaign copy entered public fixtures. The revised poster has not been approved or rebuilt as a final PPT.

## Final self-audit — 0.3.3

Three verified issues were fixed:

1. Text margins/wrapping/anchor/paragraph spacing mutations could pass the old saved-file audit. These are now checked.
2. A picture could be changed to an ellipse mask or have extra alpha transforms while retaining its media bytes/crop. These changes are now flagged by the basic audit.
3. python-pptx textboxes defaulted to shape-to-fit-text, allowing an editor to resize approved geometry. The builder now sets no-autofit; the audit verifies it. Fixed geometry does not itself detect text overflow; real rendering remains required.

Three new synthetic tests brought the local suite to 24 passing tests. The existing private 38-object case was rebuilt with no-autofit, audited and rendered with LibreOffice; all 21 native text fragments were found in the rendered PDF, and the full slide was visually checked for layout/overflow. This is a technical regression, not a fresh artistic approval.

The workflow now explicitly preserves an existing preview-approval agreement when a later message requests editable PPT output. Autonomy over layout choice is not permission to skip an already-agreed checkpoint.

The Agent Skills specification, Claude Code installation paths and WorkBuddy local-upload instructions were rechecked against the official sources linked in README. No new client end-to-end compatibility claim is made. Script checks cover the basic builder, not every arbitrary Office visual effect, occlusion or semantic correctness. A protected image source must actually be the original; a hash cannot establish provenance by itself.

The 0.3.3 release ZIP was extracted into a fresh directory; package metadata/links passed, every extracted file matched the source, and its standalone scripts built and audited the private 38-object fixture successfully. Installed public files also match the release source; private references and preferences were preserved.

## Reference-library expansion — 0.4.0

The private source collections were recovered and all 141 PDF pages were visually reviewed as contact sheets: 95 international positions and 142 domestic positions (237 before deduplication). Four pairs of international pages match at decoded-pixel level; 20 domestic repetitions were flagged visually, not certified as project-level deduplication. Twenty-four domestic positions are editorial trend visuals. Full-resolution text transcription, translation, outcome verification and unique-project counting have not been completed. A separate folder of 95 JPGs is not added to that total; equivalence to the PDF pages has not been established individually.

The private index records every position, its page and within-page location, visual type, a candidate mechanism and review limits. It is retained locally, not shipped. The 32 public mechanism cards are original generic studies, not one-to-one copies of the source boards; related cards also express synthesis from the poster workflow. They supplement the 14 subject categories, and neither count represents a complete census of commercial cases.

Four overview sheets containing all 32 new cards were rendered with a CJK-capable font configuration and visually inspected. Metadata, in-package links, subject cross-references and SVG external-resource checks passed. Mutation probes confirmed rejection of an unknown subject ID and an external image dependency in an overview. All 24 existing reconstruction tests still pass. A freshly extracted 0.4.0 installation ZIP passed validation and matched the source byte-for-byte. This is reference-library and packaging validation, not a new real-case poster acceptance test or cross-model/client aesthetic guarantee.

## Public release verification

The [first GitHub CI run](https://github.com/pansunian/caseboard-ppt/actions/runs/46391638302) passed all four OS/Python combinations for commit `92bda868a1c75f94a21a78fb9c86fe02d1f95646`, the v0.4.0 release target. The public repository reports MIT licensing. The published installation ZIP was downloaded again and matched the local artifact and release manifest SHA-256: `5127fe1cd637a0dc37d134b1ff549c79e49a5ec3cda3f741abc9419e9e9d4364`. These results do not extend to desktop-client visual editing or design quality.
