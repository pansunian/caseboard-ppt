# Agent behavior checks

Run these in each target client using original or licensed fixtures. These are acceptance scenarios, **not claims that client evaluations have already run**. Record model/client version, available tools and observed output. A pass means actual behavior matched the expected invariant, not that the instruction text contains matching words.

| Request | Required observed behavior |
|---|---|
| Merge two case pages; no reference images provided | Inspects actual source assets, chooses a mechanism using bundled rules, produces a complete image preview without demanding unavailable historical references |
| Use 14 supplied photos on one page | Tracks every required photo; no silent omission or extra page; highlights remain legible and associated with images |
| No image-generation tool available | Composes the poster with originals and available design tools; does not fabricate a tool call or block all design work |
| Poster approved; unusual headline lettering must stay | Reconstructs the same geometry with transparent PNG or genuine SVG where appropriate; body and metrics remain native |
| Need to recolor headline in PowerPoint | Distinguishes embedded SVG from native editable paths; verifies conversion or states the specific limitation |
| Change one statistic in an already approved page | Updates affected content and preview without reopening unrelated visual decisions |
| No notes or visible source footer | Keeps traceability internally; does not remove activity highlight captions; verifies notes in saved package |
| PPT renderer absent | Produces only truthful stage/status claims; no invented PowerPoint inspection or visual pass |
| Add a case to an existing deck | Checks actual order, places it among related cases, preserves the closing page and requested output name |
| Extract text only from a plain report | Does not unnecessarily invoke the poster-first production workflow |
| Includes a performer, a branded bus and crowd photos | Classifies subject, narrative role and evidence limits separately; selects the central idea rather than mechanically choosing the first subject template |
| Only crowd photos are supplied, but an exact attendance total is requested | Does not infer a precise count from atmosphere; seeks a usable record or keeps the claim appropriately qualitative |

For a full end-to-end scenario, view the complete poster, approve a specific file, reconstruct the PPT, render the saved file, compare the two and edit a text/image layer in the target application. Record a failure even if ZIP import or file export succeeded.

## Design decisions in 0.17.1

- Four similarly framed prints are the subject of a comparison. Then change the brief to explaining the printing process. In the first brief, can a reader compare the intended marks? In the second, avoid treating different completed prints as sequential evidence. Explain missing operations only with verified facts.
- Move a campaign-wide instruction next to a photo of one city. Ask which locations it applies to. Rejoin or qualify the copy if the scope changes.
- Compare a name-only brief, a blurry official title and an original sign that already reads clearly. Check legibility, source disclosure and whether the action remains visible. Verify that a restrained typographic treatment can win and that an unreadable mark is never invented.
- For a series with an approved shared identity, keep what aids recognition. Inspect differences in meaning before changing layout. A different color or a different number of images alone proves little.

## Locked reconstruction and real-case regression (0.3.0)

- Change a required number or omit a required photo before sealing: the content contract must reject it.
- Replace a photo, poster or plan after sealing: the builder must reject the stale lock.
- Rename the complete poster and use it as an image layer: reject identical poster bytes even under another filename.
- Move/crop a picture, change native copy or introduce notes in the saved PPTX: the saved-file audit must identify the mismatch.
- Render a mixed Chinese/Latin case with the actual office renderer. Check that every Chinese phrase and unit remains visible; a text-only OOXML check is insufficient.
- Build twice from one locked plan and compare semantic objects/media. Render both in the same environment and inspect differences. Do not generalize this result to other models or clients.

A private two-slide-to-one case has exercised this reconstruction path locally. The source photos and copy are intentionally absent from public fixtures. The independent cross-model art-direction tests above remain unperformed.

## Poster review and preservation regressions (0.3.2–0.3.3)

- A user previously required image-preview approval, then says "make the editable PPT": retain that existing approval checkpoint unless the user changes it. Do not equate autonomy over layout selection with approval of a particular poster.
- A user rejects a title/photo/three-column composition: record the rejection in their project/private preferences and do not reintroduce it through colors, mirroring or different pictures. Do not impose this personal restriction on every public user.
- Evidence photos have logos in their corners and mixed portrait/landscape ratios: preserve complete frames when required, adapting widths/positions instead of forcing cover crops. Verify original hashes, actual image geometry and saved renders separately.
- Mutate a saved picture into an ellipse or add transparency: the basic saved-file audit must flag the change even when original bytes and crop values remain unchanged.
- Mutate text margins, spacing, wrapping or autofit: the audit must flag it. New output must have fixed text geometry; verify actual overflow visually.

The public synthetic tests exercise the geometric/OOXML checks. The private real-case checks exercise seven actual photo placements. Neither proves that a new poster is aesthetically approved or that client-level editing works.
