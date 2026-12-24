"""Run with python -B test_community.py in a fresh process."""
import os, tempfile, runpy, tkinter as tk
from pathlib import Path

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
        smoke()
