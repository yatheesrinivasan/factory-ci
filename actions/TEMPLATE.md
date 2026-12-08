# Module README template

Copy to `actions/<family>/<module>/README.md` and fill in every section, in this order. Target length is 50–150 lines. The reader is a **product engineer deciding whether to use the module**, not a platform maintainer.

1. **Title + one sentence.** This mirrors `description:` in `action.yml`.
2. **Overview.** Say in 2–4 sentences what it does, when to use it, and which tool it wraps.
3. **Prerequisites.** Cover runner OS/tools, required checkout, network access, and the job `permissions:` it needs. A composite action cannot declare `permissions:` itself.
4. **Usage.** Give the smallest valid YAML block, pinned to a release tag.
5. **Inputs.** Give a table of every input, required inputs first: name, required, default, description.
6. **Outputs.** Give a table, or write "None".
7. **Behaviour on failure.** Say what fails the step and what only warns.
8. **Notes & limitations.**
9. *(optional)* **Troubleshooting.** List symptom → cause → fix.
