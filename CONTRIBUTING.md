# Contribute a change

## First pull request · Primera contribución

1. [Pick a task](README.md#first-contribution). Check comments, assignees and open PRs, then state what you will check. Elige una tarea libre y comenta cómo la comprobarás.
2. For docs, edit the named file with GitHub’s pencil, preview the change and propose it from your fork. Check links and verify every instruction you changed. Para documentación, usa el lápiz de GitHub, revisa la vista previa y comprueba los pasos. No hace falta ejecutar pruebas de código para corregir solo texto.
3. For Python, follow the README setup. For offline model tests on Windows with Python 3.14 and port 11584 free, run `python -B test_remote_models.py -v`. Para código, sigue la instalación del README e indica los comandos y resultados reales.
4. Open one PR against main. Include the issue, what changed, what you verified and any limits. Usa datos inventados. Nunca incluyas manuscritos reales, rutas personales ni secretos. [Example · Ejemplo](https://github.com/FUNDSEARCHPRO/local-writing-studio/pull/26).

**Example report · Ejemplo ficticio** — “Closes #39. Added a three-line outline. Checked the chapter count against writer.create. I did not test the UI.” Adapt this to your actual work.

## Privacy-safe bug report · Informe de error sin datos privados

**Fictional example (English; replace the environment with your actual details)**

- Version and environment: commit `9a936d4`, Windows 11, Python 3.14, English launcher; no model used.
- Steps: create `example.txt` containing only `A quiet garden`. In New book, enter the fictional title `Paper Garden` and a short invented brief, select Attach reference, choose the file and click Create.
- Expected: a message explaining that the reference is too short and how to proceed. Observed: the Book setup dialog says that scan-only PDFs require OCR, even though the source is plain text.
- Privacy: report only the example filename and invented sentence. Omit the full path, private prompts, manuscripts, and unredacted logs or screenshots.

**Ejemplo ficticio (español; sustituye el entorno por tus datos reales)**

- Versión y entorno: commit `9a936d4`, Windows 11, Python 3.14, inicio en español; sin usar ningún modelo.
- Pasos: crea `ejemplo.txt` que solo contenga `Un jardín azul`. En Nuevo libro, escribe el título ficticio `Jardín de papel` y una breve descripción inventada; selecciona Adjuntar fuente, elige el archivo y pulsa Crear.
- Resultado esperado: un mensaje que explique que la fuente es demasiado corta y cómo continuar. Resultado observado: el cuadro de error indica que los PDF escaneados requieren OCR, aunque el archivo es texto plano.
- Privacidad: indica solo el nombre del archivo de ejemplo y la frase inventada. Omite la ruta completa, las instrucciones privadas, los manuscritos y los registros o capturas sin censurar.

For more guidance, see [Support](SUPPORT.md). Para más información, consulta [Support](SUPPORT.md).

## Review checklist · Revisión

For code changes, consult [the backlog](BACKLOG.md). Describe your intended change before starting a large feature. Fork the repository and work on a short-lived branch. Use invented examples only.

For code changes, run the tests in the README and check both launchers when changing controls. Keep the model prompts and the displayed language separate. Add a regression test for a bug fix. The default ignore list excludes unknown files. Add a precise exception for each new source file after reviewing its contents.

Inspect `git diff --cached` before committing. Send one focused pull request describing user impact and test results. Contributions should be yours to license under MIT. Reviews consider behavior, privacy, readability and test evidence. Treat other contributors respectfully and keep criticism specific to the change.
