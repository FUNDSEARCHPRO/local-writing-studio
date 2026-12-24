"""Localize interface strings only. Never modify user text or model IDs."""
import os
SPANISH = os.environ.get("STUDIO_LANG") == "es"
ES = dict(line.split("|", 1) for line in """
Author|Autor
Reviewer|Revisor
Intensity|Intensidad
+ New book|+ Nuevo libro
Open book|Abrir libro
Brief & notes|Idea y notas
Export|Exportar
Open folder|Carpeta
Pause|Pausa
Start / Resume|Iniciar / Seguir
One chapter|Un capítulo
Plan only|Planificar
Story rules|Reglas
Check manuscript|Revisar texto
Second draft|Segundo borrador
Auto-edit after full draft|Editar al terminar el borrador
Your books|Mis libros
ACTIVITY|ACTIVIDAD
Chapter|Capítulo
Progress|Avance
Words|Palabras
From idea to first draft|De la idea al primer borrador
Save edits|Guardar cambios
Chapter plan|Plan del capítulo
Review notes|Notas de revisión
Your book brief|Idea del libro
Start / Resume will plan and write the book.|Iniciar / Seguir planifica y escribe el libro.
New book|Nuevo libro
Working title|Título provisional
Chapters|Capítulos
Words per chapter|Palabras por capítulo
Attach reference|Adjuntar fuente
 Optional| Opcional
Brief    /    Idea, audience, tone, rules and ending|Resumen, público, tono, reglas y desenlace
Optional chapter titles    /    One per line overrides chapter count|Títulos opcionales, uno por línea. Sustituyen la cantidad de capítulos.
Create & start|Crear e iniciar
Create|Crear
Books|Libros
Your manuscripts|Mis manuscritos
Open selected|Abrir selección
Open a community revision|Abrir una revisión
Author instructions|Indicaciones del autor
Brief and continuity rules for all remaining chapters|Resumen y reglas para los capítulos restantes
Reference text   /   Studio selects excerpts for each section|Texto de referencia para cada sección
Save instructions|Guardar indicaciones
Title|Título
Chapter goal|Objetivo del capítulo
Continuity notes for later chapters|Notas para los próximos capítulos
Save chapter plan|Guardar plan
Draft review|Revisión del borrador
Open review folder|Abrir carpeta de revisión
Story rules and series notes|Reglas y notas de la serie
Save rules|Guardar reglas
Manuscript check|Revisión del manuscrito
Writing|Escritura
Editing|Edición
Not started|Pendiente
Open revision folder|Abrir revisiones
Compare drafts|Comparar versiones
READY|LISTO
PAUSED|EN PAUSA
PAUSING|PAUSANDO
WORKING|EN CURSO
COMPLETED|FINALIZADO
Queued|En espera
Drafted|Redactado
Edited|Editado
Needs review|Revisar
Ready|Listo
Draft ready for review|Borrador listo para revisar
Starting local writer.|Iniciando el modelo local.
Preparing second draft|Preparando el segundo borrador
Fiction|Ficción
Nonfiction|No ficción
Light|Leve
Moderate|Moderada
Aggressive|Intensa
Story terms, separated by commas (500 characters)|Términos separados por comas (500 caracteres)
Flag for review, one phrase per line (500 characters)|Marcar para revisar, una frase por línea (500 caracteres)
Reject verbatim phrases, one per line (500 characters)|Evitar estas frases, una por línea (500 caracteres)
Cast and rules (2400 characters). For exact text use a line like REQUIRE 1 the red kite|Personajes y reglas (2400 caracteres). Ejemplo de texto obligatorio REQUIRE 1 el barco azul
""".strip().splitlines())

def tr(value):
    return ES.get(value, value) if SPANISH else value

def original(value):
    return next((k for k,v in ES.items() if v == value), value) if SPANISH else value
