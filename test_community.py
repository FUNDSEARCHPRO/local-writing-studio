"""Run with python -B test_community.py in a fresh process."""
import json, os, tempfile, runpy, tkinter as tk
from pathlib import Path
from unittest.mock import ANY, patch

def check_stream_reply():
    import localai

    client = localai.Local('synthetic')
    updates = []
    client.on_live = updates.append
    first = b'{"message":{"content":"Paper "},"done":false}'
    partial = b'{"message":{"content":"skies"},"done":false}'
    final = b'{"message":{"content":"skies"},"done":true}'

    # Advance far enough to publish a live update without sleeping.
    with patch('localai.time.monotonic', side_effect=[10, 11]):
        try:
            client.stream_reply([first, partial])
        except RuntimeError as exc:
            assert 'Generation interrupted before completion' in str(exc)
        else:
            raise AssertionError('Accepted an incomplete reply')
    assert updates == [(2, 2.0), None]

    updates.clear()
    with patch('localai.time.monotonic', side_effect=[10, 11]):
        reply = client.stream_reply([first, final])
    assert reply['message']['content'] == 'Paper skies'
    assert updates == [(2, 2.0), None]


def check_long_title_folders():
    import localai, writer

    # The folder slug stops before the only difference between these titles.
    prefix = 'The-Clockwork-Gardens-of-Silverbrook-Book-'
    assert len(prefix) == 42
    titles = [prefix + 'One', prefix + 'Two']
    paths = [
        writer.create(writer.BOOKS, title, 'Example', 'Fiction',
                      'A garden clock loses an hour.', 1, 300, localai.MODELS[0], '')
        for title in titles
    ]
    assert not paths[0].samefile(paths[1])
    assert [writer.read(path)['title'] for path in paths] == titles


def check_read_only_project():
    import writer

    path = writer.create(writer.BOOKS, 'The Last Ferry', 'Example', 'Fiction',
                         'A ferry crosses the bay.', 1, 300, 'fixture', '', 'Departure')
    saved = writer.read(path)
    saved['chapters'][0].update(parts=['The ferry left at dawn.'], state='Drafted')
    writer.save(path, saved)
    book_file = path / 'book.json'
    original = book_file.read_bytes()

    edited = writer.read(path)
    edited['chapters'][0]['parts'] = ['The ferry left at dusk.']
    denied = PermissionError('Permission denied for book.json')
    with patch('writer.os.replace', side_effect=denied) as replace, patch('writer.time.sleep'):
        try:
            writer.save(path, edited)
        except PermissionError as exc:
            # Studio displays the exception text in its error dialog.
            assert 'Permission denied' in str(exc) and 'book.json' in str(exc)
        else:
            raise AssertionError('Save appeared to succeed in a read-only project')

    replace.assert_called_with(ANY, book_file)
    assert book_file.read_bytes() == original
    assert writer.read(path) == saved


def check_history_preserves_previous_save():
    import writer

    original_brief = 'A baker finds a map in a flour sack.'
    updated_brief = 'The map leads the baker to a hidden mill.'
    path = writer.create(writer.BOOKS, 'The Hidden Mill', 'Example', 'Fiction',
                         original_brief, 1, 300, 'fixture', '')
    book = writer.read(path)
    book['brief'] = updated_brief
    writer.save(path, book, backup=True)

    history = list((path / 'History').glob('*.json'))
    assert len(history) == 1, history
    previous = json.loads(history[0].read_text(encoding='utf-8'))
    current = json.loads((path / 'book.json').read_text(encoding='utf-8'))
    assert previous['brief'] == original_brief
    assert current['brief'] == updated_brief


def check_chapter_word_limits(root):
    import writer

    def create(n, words):
        return writer.create(root, 'Moon Ferry', 'Example', 'Fiction',
                             'A ferry sails to the moon.', n, words, 'synthetic', '')

    for n, words in [(1, 150), (60, 10000)]:
        path = create(n, words)
        assert path.is_dir()
        book = writer.read(path)
        assert (book['n'], book['words']) == (n, words)
        assert not writer.chapters(book)

    for n, words in [(0, 300), (61, 300), (2, 149), (2, 10001)]:
        try:
            create(n, words)
        except ValueError:
            pass
        else:
            raise AssertionError(f'Accepted {n} chapters with {words} words per chapter')


def check_outline_titles():
    import localai, writer

    def create(outline):
        return writer.create(writer.BOOKS, 'Lantern Lake', 'Example', 'Fiction',
                             'Two boats follow a light.', 2, 300, localai.MODELS[0], '', outline)

    before = set(writer.BOOKS.glob('*'))
    try:
        create('First Light\n  FIRST light  ')
    except ValueError:
        pass
    else:
        raise AssertionError('Accepted duplicate chapter titles')
    assert set(writer.BOOKS.glob('*')) == before

    path = create('First Light\n  Last Light  ')
    assert [c['title'] for c in writer.read(path)['chapters']] == ['First Light', 'Last Light']


def check_chapter_initial_state():
    import writer

    first = writer.chapter('Low Tide', 'Find the lost bell.')
    second = writer.chapter('Nightfall', 'Guide the ferry home.')

    assert first['title'] == 'Low Tide'
    assert first['goal'] == 'Find the lost bell.'
    assert second['title'] == 'Nightfall'
    assert second['goal'] == 'Guide the ferry home.'
    for chapter in (first, second):
        assert chapter['state'] == 'Queued'
        assert chapter['memory'] == ''
        assert chapter['parts'] == []
        assert chapter['issues'] == []

    first['parts'].append('A brass bell lay in the sand.')
    first['issues'].append('Explain how the bell got there.')
    assert first['parts'] == ['A brass bell lay in the sand.']
    assert first['issues'] == ['Explain how the bell got there.']
    assert second['parts'] == []
    assert second['issues'] == []


def check_outline_overrides_chapter_count():
    import localai, writer

    titles = ['The Signal', 'Low Tide', 'Safe Harbor']
    path = writer.create(writer.BOOKS, 'Beacon Bay', 'Example', 'Fiction',
                         'A sailor follows a beacon.', 5, 300, localai.MODELS[0], '',
                         '\n\n'.join(titles))
    book = writer.read(path)
    assert book['n'] == 3
    assert [c['title'] for c in book['chapters']] == titles


def check_paragraph_joining():
    import writer

    # A chapter without paragraphs has no text at all.
    assert writer.text({'parts': []}) == ''
    # One paragraph is returned unchanged.
    single = 'The harbour bell rang once.'
    assert writer.text({'parts': [single]}) == single
    # Three paragraphs keep their order and are separated by one blank line.
    joined = writer.text({'parts': ['The tide turned.',
                                   'A lamp lit the pier.',
                                   'The ferry left at dawn.']})
    assert joined == ('The tide turned.\n\nA lamp lit the pier.\n\n'
                      'The ferry left at dawn.')
    # The separator never becomes a trailing line.
    assert joined.count('\n\n') == 2
    assert not joined.endswith('\n')


def check_utf8_text_import(folder):
    import formats

    sentence = 'Lucía found a tiny moon in her teacup.'
    for encoding in ('utf-8', 'utf-8-sig'):
        path = folder / f'{encoding}.txt'
        path.write_text(sentence, encoding=encoding)
        assert formats.source(path) == sentence, encoding


def check_markdown_export():
    import localai, writer

    path = writer.create(writer.BOOKS, 'A Mar\u00e9 de Papel', 'J\u00falia Exemplo',
                         'Fiction', 'Three invented scenes.', 3, 300,
                         localai.MODELS[0], '', 'Farol\nCais\nManh\u00e3')
    book = writer.read(path)
    for chapter, parts in zip(book['chapters'], [
        ['A luz acendeu.', 'O vento mudou de dire\u00e7\u00e3o.'],
        ['O barco chegou.', 'Ningu\u00e9m saiu do cais.'],
        ['O dia clareou.', 'J\u00falia ouviu o sino.'],
    ]):
        chapter.update(parts=parts, state='Drafted')

    writer.export_text(path, book)
    actual = (path / 'Manuscript.md').read_text(encoding='utf-8')
    assert actual == (
        '# A Mar\u00e9 de Papel\n\nJ\u00falia Exemplo\n\n'
        '## 1. Farol\n\nA luz acendeu.\n\nO vento mudou de dire\u00e7\u00e3o.\n\n'
        '## 2. Cais\n\nO barco chegou.\n\nNingu\u00e9m saiu do cais.\n\n'
        '## 3. Manh\u00e3\n\nO dia clareou.\n\nJ\u00falia ouviu o sino.'
    )


def check_short_chapter_warning():
    import localai, writer

    path = writer.create(writer.BOOKS, 'Rain', 'Example', 'Fiction',
                         'An invented storm.', 1, 150, localai.MODELS[0], '', 'Clouds')
    book = writer.read(path)
    # New projects require at least 150 words. Use 100 only for the export calculation.
    book['words'] = 100
    for count, expected in [(69, True), (70, False), (71, False)]:
        book['chapters'][0].update(parts=[' '.join(['rain'] * count)], state='Drafted')
        writer.export_text(path, book)
        review = (path / 'Review.md').read_text(encoding='utf-8')
        assert f'| {count} words' in review, count
        assert ('Short of requested length.' in review) == expected, count


def check_word_count_whitespace():
    import writer

    # Empty and whitespace-only text has no words, whatever the whitespace.
    assert writer.wc('') == 0
    assert writer.wc('   ') == 0
    assert writer.wc('\t\n  \r\n') == 0
    # Runs of spaces count as one separator, as the issue asks.
    assert writer.wc('uno  dos') == 2
    # Tabs and newlines separate words too, and edge whitespace is ignored.
    assert writer.wc('  uno\tdos\ntres  ') == 3
    # Accented words are ordinary words.
    assert writer.wc('el niño comió jamón') == 4


def check_repeated_prose():
    import writer

    passage = (
        'The little ferry left the harbour at dawn. Mira carried a basket of apples '
        'to the upper deck and watched the fishing boats head towards the island. '
        'By the time the bell rang, the sun had cleared the hills and a line of '
        'bright windows appeared along the shore.'
    )
    control = (
        'In the workshop, a carpenter opened a drawer of brass hinges. Each piece '
        'needed a different screw, so he sorted them into shallow trays. A customer '
        'had asked for a cabinet with folding doors, and the first sketch lay pinned '
        'beside the bench under a small green lamp.'
    )
    assert writer.wc(passage) > 45 and writer.wc(control) > 45
    assert writer.problem(passage, set()) == ''
    assert writer.problem(passage + '\n\n' + passage, set()) == 'Repeated prose'
    seen = set(writer.grams(passage))
    assert writer.problem(passage, seen) == 'Repeated prose'
    assert writer.problem(control, seen) == ''


def check_empty_chapter_numbering():
    import writer

    # A middle chapter with no paragraphs keeps the numbers of its neighbours.
    book = {'chapters': [
        writer.chapter('First Light', 'Open on the harbour.'),
        writer.chapter('Silent Cargo', 'Hold this chapter empty.'),
        writer.chapter('Last Light', 'Close on the harbour.'),
    ]}
    book['chapters'][0]['parts'] = ['The lantern swayed on the pier.']
    book['chapters'][2]['parts'] = ['The ferry left before dawn.', 'Its wake faded.']
    assert writer.chapters(book) == [
        (1, 'First Light', 'The lantern swayed on the pier.'),
        (3, 'Last Light', 'The ferry left before dawn.\n\nIts wake faded.'),
    ]
    # A book whose chapters are all empty has no chapter entries.
    empty = {'chapters': [writer.chapter(t, 'Keep empty.') for t in ('One', 'Two', 'Three')]}
    assert writer.chapters(empty) == []


def check_pdf_source():
    import formats
    from PIL import Image, ImageDraw
    from reportlab.pdfgen.canvas import Canvas

    sentence = 'The ferry left the harbour at dawn.'
    with tempfile.TemporaryDirectory() as folder:
        scan = Path(folder) / 'scan.pdf'
        image = Image.new('RGB', (320, 60), 'white')
        ImageDraw.Draw(image).text((8, 12), sentence, fill='black')
        pdf = Canvas(str(scan))
        pdf.drawInlineImage(image, 40, 700)
        pdf.save()
        try:
            formats.source(scan)
        except ValueError as exc:
            assert 'OCR' in str(exc)
        else:
            raise AssertionError('Accepted an image-only PDF without OCR')

        readable = Path(folder) / 'readable.pdf'
        pdf = Canvas(str(readable))
        pdf.drawString(40, 700, sentence)
        pdf.save()
        assert formats.source(readable) == sentence


def check_access_retries():
    import writer

    # Two busy-file failures are retried without sleeping for real.
    attempts = []
    def flaky():
        attempts.append(1)
        if len(attempts) < 3:
            raise PermissionError('file in use')
        return 'saved'

    with patch('writer.time.sleep') as sleep:
        assert writer.access(flaky) == 'saved'
    assert len(attempts) == 3
    assert sleep.call_count == 2

    # An unrelated error propagates on the first attempt.
    calls = []
    def broken():
        calls.append(1)
        raise ValueError('unexpected failure')

    with patch('writer.time.sleep') as sleep:
        try:
            writer.access(broken)
        except ValueError as exc:
            assert str(exc) == 'unexpected failure'
        else:
            raise AssertionError('Let an unrelated error through')
    assert calls == [1]
    assert sleep.call_count == 0

def smoke():
    import localai, writer, formats, revision
    studio = runpy.run_path('community.pyw')['Studio']
    root = tk.Tk()
    root.withdraw()
    try:
        app = studio(root)
        root.update_idletasks()
        assert app.path is None
        assert writer.BOOKS.parent == Path(os.environ['LOCALAPPDATA'])/'LocalWritingStudioCE'
        try:
            app.load(Path.cwd())
        except ValueError:
            pass
        else:
            raise AssertionError('External folder accepted')
        p = writer.create(writer.BOOKS, 'Paper Skies', 'Example', 'Fiction',
                          'A kite finds its way home.', 1, 300, localai.MODELS[0], '', 'The gust')
        b = writer.read(p)
        b['chapters'][0].update(parts=['The kite drifted back into the garden.'], state='Drafted')
        writer.save(p,b)
        app.load(p)
        assert app.path.samefile(p)
        writer.export_text(p,b)
        dest = formats.export(p,b)
        for ext in ('pdf','docx'):
            assert 'garden' in formats.source(dest/('Draft.'+ext))
        assert revision.conflicts({'blocked':'garden'},'Garden gate')
        print('Passed UI, storage isolation, save, reopen, rule check, Word and PDF round trips.')
    finally:
        root.destroy()

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        os.environ['LOCALAPPDATA']=tmp
        check_stream_reply()
        check_long_title_folders()
        check_read_only_project()
        check_history_preserves_previous_save()
        check_chapter_word_limits(Path(tmp))
        check_outline_titles()
        check_chapter_initial_state()
        check_outline_overrides_chapter_count()
        check_paragraph_joining()
        check_word_count_whitespace()
        check_repeated_prose()
        check_empty_chapter_numbering()
        check_utf8_text_import(Path(tmp))
        check_markdown_export()
        check_short_chapter_warning()
        check_pdf_source()
        check_access_retries()
        smoke()
