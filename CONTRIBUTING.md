# Contribute a change

## First pull request · Primera contribución

1. [Pick a task](README.md#first-contribution). Check comments, assignees and open PRs, then state what you will check. Elige una tarea libre y comenta cómo la comprobarás.
2. For docs, edit the named file with GitHub’s pencil, preview the change and propose it from your fork. Check links and verify every instruction you changed. Para documentación, usa el lápiz de GitHub, revisa la vista previa y comprueba los pasos. No hace falta ejecutar pruebas de código para corregir solo texto.
3. For Python, follow the README setup. For offline model tests on Windows with Python 3.14 and port 11584 free, run `python -B test_remote_models.py -v`. Para código, sigue la instalación del README e indica los comandos y resultados reales.
4. Open one PR against main. Include the issue, what changed, what you verified and any limits. Usa datos inventados. Nunca incluyas manuscritos reales, rutas personales ni secretos. [Example · Ejemplo](https://github.com/FUNDSEARCHPRO/local-writing-studio/pull/26).

**Example report · Ejemplo ficticio** — “Closes #39. Added a three-line outline. Checked the chapter count against writer.create. I did not test the UI.” Adapt this to your actual work.

## Review checklist · Revisión

For code changes, consult [the backlog](BACKLOG.md). Describe your intended change before starting a large feature. Fork the repository and work on a short-lived branch. Use invented examples only.

For code changes, run the tests in the README and check both launchers when changing controls. Keep the model prompts and the displayed language separate. Add a regression test for a bug fix. The default ignore list excludes unknown files. Add a precise exception for each new source file after reviewing its contents.

Inspect `git diff --cached` before committing. Send one focused pull request describing user impact and test results. Contributions should be yours to license under MIT. Reviews consider behavior, privacy, readability and test evidence. Treat other contributors respectfully and keep criticism specific to the change.
