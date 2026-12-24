"""Exercise persistence with deterministic synthetic model responses."""
import json, os, tempfile, threading

class Fixture:
    count = 0
    def __call__(self, system, prompt, limit, schema=None):
        if schema:
            if "revise" in schema["properties"]:
                return json.dumps(dict(revise=False, reason="")), "stop"
            return json.dumps(dict(time="",place="",people="",change="")), "stop"
        self.count += 1
        return " ".join(f"word{self.count}x{i}" for i in range(300)) + ".", "stop"

def check():
    import writer as w, formats, localai
    stop = threading.Event()
    ai = Fixture()
    p = w.create(w.BOOKS, "Islands", "Demo", "Fiction", "Visit twelve islands.",
                 12, 300, "fixture", "", "\n".join(f"Port {i}" for i in range(12)))
    def notify(status):
        if status.startswith("Saved chapter 4,"):
            stop.set()
    w.run(p, ai, stop, notify)
    assert ai.count == 4 and w.read(p)["status"].startswith("Paused")
    first = [w.text(c) for c in w.read(p)["chapters"][:4]]
    stop.clear()
    w.run(p, ai, stop, print)
    b = w.read(p)
    assert ai.count == 12 and all(c["state"]=="Drafted" for c in b["chapters"])
    assert first == [w.text(c) for c in b["chapters"][:4]]
    dest = formats.export(p,b)
    assert "word12x299" in formats.source(dest/"Draft.docx")
    assert (dest/"Draft.pdf").stat().st_size > 1000
    try:
        localai.StrictLocal().redirect_request()
    except RuntimeError:
        pass
    else:
        raise AssertionError("Redirect permitted")
    print("Passed 12 chapters, 3600 words, pause, resume, export and redirect check.")

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["LOCALAPPDATA"]=tmp
        check()
