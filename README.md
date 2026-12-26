# Local Writing Studio · Community Edition

<a id="first-contribution"></a>
## Founding 20 · Tu primera contribución

Help writers draft and revise books offline in English and Spanish. The first 20 external volunteers with a meaningful merged PR earn [founding recognition and an optional badge](FOUNDERS.md). [See progress and contributor credits](CONTRIBUTORS.md).

Ayuda a mejorar una aplicación para escribir libros sin conexión. Los primeros 20 colaboradores externos con un aporte aceptado recibirán un reconocimiento. Puedes participar en español. **Volunteer only · Participación voluntaria y sin remuneración.**

### Pick one task · Elige una tarea

| Start here · Para empezar | Estimate · Tiempo aprox. | What to show · Ejemplo |
|---|---|---|
| [Spanish guide · Guía en español #39](https://github.com/FUNDSEARCHPRO/local-writing-studio/issues/39) | 20–30 min | Tres títulos ficticios y el resultado de repetir uno. |
| [Bilingual glossary · Glosario #51](https://github.com/FUNDSEARCHPRO/local-writing-studio/issues/51) | 30–45 min | Pair each label with its Spanish equivalent and purpose. |
| [First project · Primer proyecto #54](https://github.com/FUNDSEARCHPRO/local-writing-studio/issues/54) | 30–45 min | Save a fictional book and show how to reopen it on Windows. |
| [First PR guide · Guía de GitHub #55](https://github.com/FUNDSEARCHPRO/local-writing-studio/issues/55) | 30–45 min | Walk through a fork and include a fictional test report. |
| [Python test · Prueba de Python #49](https://github.com/FUNDSEARCHPRO/local-writing-studio/issues/49) | 20–40 min | Change one chapter and check the other stays empty. |

No GPU or model download required. Estimates exclude setup. Check comments and linked PRs before starting. If available, comment **“I’ll take this and verify it by …”**. If claimed, [choose another beginner issue](https://github.com/FUNDSEARCHPRO/local-writing-studio/issues/?q=is%3Aopen+is%3Aissue+label%3A%22good+first+issue%22+no%3Aassignee+comments%3A0).

No necesitas GPU ni descargar modelos. Revisa los comentarios y las propuestas antes de empezar. Si está libre, comenta **«Me gustaría hacerlo. Lo comprobaré así…»**. [Cómo enviar tu aporte](CONTRIBUTING.md).

**Already contributed?** If someone asks how to get involved, share [this starter table](https://github.com/FUNDSEARCHPRO/local-writing-studio#first-contribution) with them. No mass messages or unsolicited tags. ¿Alguien te preguntó cómo participar? Comparte esta tabla con esa persona.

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

## Uninstall safely

There is no separate uninstaller, and you do not need one. The app runs from the folder you extracted it into, so removing it is a matter of backing up your work and deleting that folder.

1. **Back up your projects first.** Copy your book project folders, and any exported manuscripts, to a safe place outside the app folder. If you are not sure where a project lives, open it in the app and check before you delete anything.
2. Close Local Writing Studio.
3. Delete the folder you extracted the app into, including `Setup.cmd`, `Start Community.cmd` and `Iniciar en espanol.cmd`. This also removes the local environment that `Setup.cmd` created inside that folder.
4. Delete any shortcuts you made to the launchers.

**What not to delete:** Python, Ollama and your downloaded Ollama models are shared with other programs and were not installed by this app. Leave them in place unless you are removing them for other reasons. If you do want to remove a model, do it through Ollama, not by deleting app files.

Your backed up projects are plain folders, so you can reinstall later by extracting the app again and opening the project from its backed up location.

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
