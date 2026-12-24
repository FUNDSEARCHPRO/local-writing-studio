# Local Writing Studio · Community Edition

Plan a book, draft one chapter at a time and compare revisions in a Windows desktop app. Use local Ollama models for writing, review and editing. No hosted AI account is required.

[Inicio en español](ESPANOL.md) · [Contributing](CONTRIBUTING.md) · [Privacy](SECURITY.md)

![English writing workspace with an invented lighthouse story](studio-en.png)

## Run the 1.0 release candidate

1. On Windows 11, install [Python](https://www.python.org/downloads/windows/) with Tk and the python command available, plus [Ollama](https://ollama.com/download/windows). Tested with Python 3.14. Use a local text model. For example, run `ollama pull qwen3.5:4b-q4_K_M` if you need this model. Downloads require internet and several GB of space.
2. Extract all files into a writable folder. Run **Setup.cmd** once to install document tools into a local virtual environment. No administrator privileges are needed.
3. Run **Start Community.cmd** or **Iniciar en espanol.cmd**. Choose an installed model for each role. They can be the same. Restart after changing installed models.
4. Choose **+ New book**. Try this fictional brief with two chapters of 200 words each.

> An apprentice at a floating post office receives a letter dated tomorrow. Show the river rising and end with a delivery by rowboat. Write in English.

5. Use **Plan only** to inspect the outline. Select **One chapter** to test your model. Save manual edits before continuing. **Start / Resume** drafts remaining chapters. Uncheck automatic editing to review the first draft yourself. Pause waits for the current model operation. Keep Windows awake during long runs.
6. **Check manuscript** highlights potential issues. **Second draft** keeps revisions separately. **Export** creates Word and PDF files. Open the book folder for chapter text, Markdown and review notes.

## Limits

Word targets are approximate. Local generation can take several minutes per section. Timings depend on model, context and hardware. Check facts and continuity manually. Scanned PDFs require OCR elsewhere. PDF output uses Windows Georgia fonts. Some progress messages, reports and validation errors are in English. Test with a fictional book before long runs.

## Development

From a Windows terminal in this folder, run the following after setup.

```bat
.venv\Scripts\python.exe -B test_community.py
.venv\Scripts\python.exe -B test_long.py
```

These checks use temporary directories and synthetic prose. No live model is required. See [release notes](CHANGELOG.md) for live test scope.

## License

[MIT](LICENSE) covers the community code. This independent project includes no models, fonts or third-party packages. See [dependency notes](NOTICES.md).
