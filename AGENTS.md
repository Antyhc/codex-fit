# Maintaining Codex Fit

These instructions apply to work on this repository. Leave the user's Codex profile and other projects untouched.

- For the builder, README, screenshots or prompts, follow [the design checklist](docs/design.md#english). Use the six design systems for principles. Keep Codex Fit self-contained.
- Keep the first action obvious in Russian and English. Say where to paste the prompt and what happens next. Start with a report only. Keep edits and installs behind separate choices.
- Match README labels and screenshots to the interface. Check the selected scope, preview, copied prompt and recovery if copying fails. Use synthetic data for examples.
- Keep keyboard focus visible, status messages accessible and errors actionable. Check narrow screens at 320 CSS pixels and enlarged text at 200%. Never rely on color alone.
- Keep documentation, images and reusable examples in `docs/`, `docs/assets/` and `docs/examples/`. Use temporary directories for test runs and build output. Before handing off, check the diff and untracked files for leftover artifacts. Leave unrelated user files untouched.
- Edit the source guides and scripts first. Follow [the contribution guide](.github/CONTRIBUTING.md#english) to sync embedded copies and run the relevant tests. Report which browsers, clients and platforms you actually checked.
