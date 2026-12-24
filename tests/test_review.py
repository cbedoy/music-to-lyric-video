import json
import re
import subprocess

from test_check import make_doc

from lyricvideo.ingest import ingest
from lyricvideo.review import write_review


def test_review_escapes_lyrics_and_carries_the_data(tone, tmp_path):
    project = ingest(str(tone("a <b>.wav")), tmp_path / "out")
    subprocess.run(["cp", project.song, project.vocals], check=True)
    text = "</script><b>&"
    doc = make_doc([[(text, 0.5, 0.9, .9)]])
    issues = [{"line": "l001", "word": None, "code": "unmatched_line", "message": "duda"}]
    page = write_review(project, doc, issues).read_text(encoding="utf-8")

    assert page.count("</script>") == 2          # solo los cierres propios de la página
    data = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', page, re.S)[1])
    assert data["lines"][0]["words"][0]["text"] == text
    assert data["issues"] == issues
    sample = data["samples"][0]
    assert sample["word"] == "l001w01" and len(sample["peaks"]) == 400
    assert sample["from"] <= 0.5 < sample["from"] + 2
    assert max(sample["peaks"]) > 0.05
