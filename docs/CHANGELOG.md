# Changelog

Full release history. Plugin Manager shows only the short `changelog` in `metadata.txt`
(keep that field to the latest few versions).

## 0.10.5

- Plugin version is shown beside the language buttons and in Help (`metadata.txt`).
- Centered two-step bar: 1 Generate, 2 Run / Apply filter / Open tool, with readable done-state colors.
- Code, Expression, and Processing each choose a vector layer from that tab’s list before Generate or Refine.
- History restores up to 12 earlier prompt/output actions per tab; the API key is never stored.
- Refine revises the current output from a short instruction and does not run, filter, or open a tool. An empty Refine dialog stays open with a bilingual message.
- Save and Apply to all tabs require URL and model, plus an API key except on localhost.
- Run-result dialog can show optional bar/pie charts for numeric tables, with unit abbreviations (`ha`, `m²`, `n`, `%`) and a short legend. Chart buttons are icons.
- Help, README, and bilingual status messages cover the new workflow.

## 0.10.4

- Apply filter rejects Field Calculator / geometry expressions (`$geometry`, `area()`, `transform()`, …) before they hit OGR, with a clear bilingual message.
- Expression system prompt, samples, help, and tooltips steer users to provider SQL subset filters.
- After Generate, calculator-style output shows an alert instead of inviting Apply filter.
- Generate requires a vector layer (active layer on Code; selected layer on Expression/Processing) and shows a clear message when missing.
- While generate, connection test, or code run is in progress, other tabs and side actions stay locked; only Cancel on the owning operation remains.
- Light-theme status/progress/hint colors use clearer info panels; run results render tables with RTL headers and LTR values.
- Run-result dialog exports: Copy, TXT, HTML, CSV, Excel (.xlsx), and PDF (not on the main dock).
- Help tab, README, and README.txt updated for layer checks, busy lock, filter safety, and export.
- Run-result viewer (and HTML/PDF export) uses bundled Vazirmatn for Persian and English.

## 0.10.3

- First-run next-step guidance when a tab has no URL/model yet.
- **Apply to all tabs** copies one connection to Code, Expression, and Processing (plain-key confirm at most once).
- Prompt drafts and the last open tab are remembered in QGIS settings (no secrets).
- Sample buttons replace the request text and point the user to Generate; one extra sample per tab.
- Generate is the primary action; Run / Apply filter / Open tool stay disabled until there is output.
- Success lines after save/test/apply-all tell the user the next step.
- Language flags are smaller and sharper; the English (UK) flag uses correct blue/white/red geometry.
- `icon.png` resized/optimized for a lighter install zip.
- Processing toolbox listing is cached between Generate calls in the same session.
- Upload zips build into local `qgis-upload/` (gitignored).

## 0.10.2

- Author display name set to `program4dev`.

## 0.10.1

- Packaging fixes for plugins.qgis.org security scan: exclude tests/scripts from the zip, normalize file modes to 0644, ship `.bandit` / `.secrets.baseline`.

## 0.10.0

- First public (non-experimental) release for the QGIS Plugin Manager (`experimental=False`).

## 0.9.1

- Success status lines (connection OK, saved, copied, cleared) return to Ready after 4 seconds; errors and guides stay.

## 0.9

- Bilingual Help tab with clear steps from connection through generate, copy, run, filter, and Processing safety notes.

## 0.8.1

- Puts Vazirmatn in button and status stylesheets so Qt no longer keeps the app default face.

## 0.8

- Bundles local Vazirmatn v33.003 (OFL) for UI text; verifies font hashes at packaging time.
- Code and run-report panels keep the system monospace font.

## 0.7

- Declares QGIS 3.40-4.99 compatibility (`qgisMaximumVersion=4.99`).
- Drops unused compiled `resources.py` (PyQt5); icon loads from `icon.png`.
- Release checks reject direct PyQt5/PyQt6/PySide imports and require a QGIS 4 maximum version.
- Processing flag checks tolerate missing enum members across releases.

## 0.6

- Run confirmation shows a risk summary, copy-of-data guidance, and that Cancel cannot stop a run in progress.
- Generation uses `max_tokens` and truncates oversized replies; cloud URLs show a cost hint.
- LICENSE, release checklist, and a clean zip builder for plugins.qgis.org packaging.
- QGIS smoke script checks import and dock construction.

## 0.5

- FA and EN buttons switch the dock, menu, warnings, and guides between Persian and English.
- Floating dock fits the usable screen; connection and status areas scroll.
- Clearer run confirmation and larger copyable result text.
- Mixed Persian and number lines keep Latin units left to right.
- Busy bar and wait cursor while main-thread code runs.

## 0.4

- Connection form collapses after a successful test or save.
- Ollama and LM Studio fill a local URL without clearing the stored key.
- Progress shows elapsed seconds; filter undo restores one previous subset.
- Processing suggestions use toolbox titles; sample prompts fill an empty box.

## 0.3

- Processing tab suggests installed tools and their order, then opens the official dialog.

## 0.2

- Generate, run, and filter buttons call the saved model and QGIS.

## 0.1

- Separate model connection for the code tab and the expression tab, with a connection test.
