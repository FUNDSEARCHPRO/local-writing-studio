# Local Writing Studio · Community Edition

<a id="first-contribution"></a>
## Founding 20 · Tu primera contribución

Help writers draft and revise books offline in English and Spanish. The first 20 external volunteers with a meaningful merged PR earn [founding recognition and an optional badge](FOUNDERS.md). [See progress and contributor credits](CONTRIBUTORS.md).

Ayuda a mejorar una aplicación para escribir libros sin conexión. Los primeros 20 colaboradores externos con un aporte aceptado recibirán un reconocimiento. Puedes participar en español. **Volunteer only · Participación voluntaria y sin remuneración.**

### Pick one task · Elige una tarea

| Start here · Para empezar | Estimate · Tiempo aprox. | What to show · Ejemplo |
|---|---|---|
| [Spanish guide · Guía en español #39](https://github.com/FUNDSEARCHPRO/local-writing-studio/issues/39) | 20–30 min | Tres títulos ficticios y el resultado de repetir uno. |
| [Privacy-safe bug report · Informe bilingüe #44](https://github.com/FUNDSEARCHPRO/local-writing-studio/issues/44) | 20–30 min | Write a fictional bug report in English and Spanish without exposing private information. |
| [First project · Primer proyecto #54](https://github.com/FUNDSEARCHPRO/local-writing-studio/issues/54) | 30–45 min | Save a fictional book and show how to reopen it on Windows. |
| [Backup and restore · Copia de seguridad #4](https://github.com/FUNDSEARCHPRO/local-writing-studio/issues/4) | 30–45 min | Document backing up and restoring a fictional book safely. |
| [Python test · Prueba de Python #11](https://github.com/FUNDSEARCHPRO/local-writing-studio/issues/11) | 20–40 min | Mock a busy local port and verify the safeguard without starting Ollama. |

No GPU or model download required. Estimates exclude setup. Check comments and linked PRs before starting. If available, comment **“I’ll take this and verify it by …”**. If claimed, [choose another beginner issue](https://github.com/FUNDSEARCHPRO/local-writing-studio/issues/?q=is%3Aopen+is%3Aissue+label%3A%22good+first+issue%22+no%3Aassignee+comments%3A0).

No necesitas GPU ni descargar modelos. Revisa los comentarios y las propuestas antes de empezar. Si está libre, comenta **«Me gustaría hacerlo. Lo comprobaré así…»**. [Cómo enviar tu aporte](CONTRIBUTING.md).

**Already contributed?** If someone asks how to get involved, share [this starter table](https://github.com/FUNDSEARCHPRO/local-writing-studio#first-contribution) with them. No mass messages or unsolicited tags. ¿Alguien te preguntó cómo participar? Comparte esta tabla con esa persona.

Plan a book, draft one chapter at a time and compare revisions in a Windows desktop app. Use local Ollama models for writing, review and editing. No hosted AI account is required.

[Inicio en español](ESPANOL.md) · [Contributing](CONTRIBUTING.md) · [Privacy](SECURITY.md)

![Local Writing Studio toolbar in English with Author, Editor, and Reviewer model selectors, an intensity selector, and buttons for creating, opening, planning, starting, pausing, reviewing, and exporting a book](studio-en.png)

## Run the 1.0 release candidate

1. On Windows 11, install [Python](https://www.python.org/downloads/windows/) with Tk and the python command available, plus [Ollama](https://ollama.com/download/windows). Tested with Python 3.14. Use a local text model. For example, run `ollama pull qwen3.5:4b-q4_K_M` if you need this model. Downloads require internet and several GB of space.
2. Extract all files into a writable folder. Run **Setup.cmd** once to install document tools into a local virtual environment. No administrator privileges are needed.
3. Run **Start Community.cmd** or **Iniciar en espanol.cmd**. Choose an installed model for each role. They can be the same. Restart after changing installed models.
4. Choose **+ New book**. Try this fictional brief with two chapters of 200 words each.

> An apprentice at a floating post office receives a letter dated tomorrow. Show the river rising and end with a delivery by rowboat. Write in English.

5. Use **Plan only** to inspect the outline. Select **One chapter** to test your model. Save manual edits before continuing. **Start / Resume** drafts remaining chapters. Uncheck automatic editing to review the first draft yourself. Pause waits for the current model operation. Keep Windows awake during long runs.
6. **Check manuscript** highlights potential issues. **Second draft** keeps revisions separately. **Export** creates Word and PDF files. Open the book folder for chapter text, Markdown and review notes.

### Which Markdown file should I open?

Both files are written to the book folder when the draft text is exported.

| File | What to look for | Fictional example |
|---|---|---|
| `Manuscript.md` | The book title, author and numbered chapters that already contain prose. | Read the scene in Chapter 1, “The Floating Post Office”, as part of the book. |
| `Review.md` | Draft status, each planned chapter’s state and word count, recorded issues, short-chapter warnings and lines marked for checking. | Chapter 2, “The Rowboat”, may be queued with 0 words; look here to see what remains to draft or review. |

Review notes are prompts for your own checks, not independent fact-checking.

## Windows setup errors

**Python is not found.** Install Python from python.org, select the option to add Python to PATH, then reopen the terminal before running `Setup.cmd` again.

**Tk is unavailable.** Reinstall Python with the Tcl/Tk option selected, then run `Setup.cmd` again.

**The virtual environment is missing.** Run `Setup.cmd` from the extracted application folder before using `Start Community.cmd`.

Do not move the application folder while it is running. If you move it later, run `Setup.cmd` again in the new location.

### Diagnostics to include in a bug report

If setup still fails, run these commands in a terminal. Share only the relevant lines in your bug report. **Before posting, redact sensitive information from diagnostic output and error messages**, including usernames, private paths, model names, manuscript text, and access tokens.

```bat
python --version
pip --version
ollama --version
ollama list
```

Also include your Windows version and the error message with sensitive details removed.

To check Tk, run `python -m tkinter`; a small Tk test window should open. From PowerShell in the app folder, run `Test-Path .\.venv\Scripts\python.exe` to check the local environment was created.

If setup was interrupted, only the local `.venv` folder may be recreated. Leave your projects and the shared Python and Ollama installations alone.

## Uninstall safely

There is no separate uninstaller, and you do not need one. The app runs from the folder you extracted it into.

1. Back up your book projects and exported manuscripts outside the app folder.
2. Close Local Writing Studio.
3. Delete the extracted application folder.
4. Delete any shortcuts you created.

Keep Python, Ollama and your downloaded models if other applications use them.  Your book library is in `%LOCALAPPDATA%\LocalWritingStudioCE\Books`, and deleting the app folder does not remove it. To restore a book, copy it back inside that folder, and verify your backup before removing anything. Deleting the app folder also does not remove Ollama or any models downloaded with it. If you also want to remove a model, run `ollama list` to see the installed models, then `ollama rm <model>` for each model you want to delete.

Your backed-up projects can be reopened after reinstalling the application.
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
