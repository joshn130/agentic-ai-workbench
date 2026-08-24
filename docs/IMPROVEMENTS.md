# Improvements and Development Commentary

This log explains how the project moved from examples in the guide to safer, testable software.

## Implemented improvements

1. **Separated planning from execution.** Folder organisation and photo naming first return a plan. This makes a dry run possible and supports the “show me first” safety rule.
2. **Protected original data.** The photo workflow copies rather than renames originals. CSV and PDF tools only read their input files.
3. **Prevented silent overwrites.** Output creation and file operations stop when a destination already exists.
4. **Added input validation.** Empty prompt sections, absent CSV columns, empty CSVs and malformed amounts give specific errors.
5. **Made results reproducible.** PDF summaries use a deterministic extractive algorithm rather than a changing remote model.
6. **Added audit-friendly state.** The watcher stores a SHA-256 fingerprint, UTC check time and target in readable JSON.
7. **Added automated tests.** Tests cover normal behaviour, validation, dry runs, copy safety, ordering and change detection.
8. **Added continuous integration.** Every GitHub push can automatically run the test suite on Python 3.11 and 3.12.
9. **Kept dependencies minimal.** Most features use the Python standard library; `pypdf` is the only runtime dependency.
10. **Documented limitations honestly.** This project does not claim to send messages or run permanently in the background. Those require user-chosen credentials and an external scheduler.

## Future improvements

- Add a Tkinter interface for users who prefer buttons to terminal commands.
- Add OCR for scanned PDFs that contain no selectable text.
- Store watcher history in SQLite and plot changes over time.
- Add schema mapping for CSV files whose amount column uses a different name.
- Add integration tests using a local HTTP test server.
- Package signed Windows releases after security review.

## Suggested honest commit sequence

Use the included commit history as it stands. If publishing manually, these are truthful messages for meaningful future edits:

- `feat: add safe file and data automation tools`
- `test: cover validation and non-destructive workflows`
- `docs: record design decisions and study evidence`
- `ci: test supported Python versions on every push`

Do not backdate commits or state that features were completed before they were actually created.

