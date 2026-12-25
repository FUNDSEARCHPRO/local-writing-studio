"""Run with python -B test_community.py in a fresh process."""
import os, tempfile, runpy, tkinter as tk
from pathlib import Path
from unittest.mock import patch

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
        check_paragraph_joining()
        smoke()
