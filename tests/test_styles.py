import json
import re
import shutil
import subprocess
from types import SimpleNamespace

import pytest
from test_captions import fake_init, project  # noqa: F401
from test_check import make_doc

from lyricvideo.captions import write_captions
from lyricvideo.cli import main
from lyricvideo.lienzo import jumps
from lyricvideo.project import Project, UserError
from lyricvideo.styles import KITS, STYLES, Film, lyric, movie, sample, shots
from lyricvideo.video import create_video

OWN = [k for k, v in STYLES.items() if "scenes" in v]


def test_phrases_follow_the_voice_and_never_overlap():
    doc = make_doc([[("hola", 1, 1.5, .9), ("mundo", 1.5, 3, .9)], [("otra", 3.1, 4, .9)], [("lejos", 20, 21, .9)]])
    out = lyric(doc)
    assert all(a["z"] <= b["a"] for a, b in zip(out, out[1:]))
    assert all(p["a"] <= p["w"][0][1] and p["z"] >= p["w"][-1][2] - .06 for p in out)
    assert out[1]["z"] < 6                                  # en el instrumental no queda letra colgada
    assert [w[3] for w in out[0]["w"]] == [0, 1]


def test_long_lines_are_split_without_losing_words():
    words = [(f"p{i}", i, i + .9, .9) for i in range(16)]
    out = lyric(make_doc([words]))
    assert max(len(p["w"]) for p in out) <= 7 and [w[0] for p in out for w in p["w"]] == [w[0] for w in words]


def test_shots_cover_the_piece_and_cut_between_phrases():
    doc = make_doc([[(f"p{i}", i * 4 + 1, i * 4 + 3, .9)] for i in range(8)])
    takes = shots(lyric(doc), ["a", "b"], 0, 34)
    assert takes[0]["a"] == 0 and takes[-1]["z"] == 34 and all(x["z"] == y["a"] for x, y in zip(takes, takes[1:]))
    assert [t["escena"] for t in takes[:3]] == ["a", "b", "a"]


def test_default_is_bedoy_and_its_video_does_not_change(project):  # noqa: F811
    folder = create_video(project, vertical=False, run=fake_init)
    assert json.loads((folder / "captions.style.json").read_text())["mode"] == "kinetic" and not (folder / "arte").exists()


@pytest.mark.parametrize("style", OWN)
def test_a_chosen_style_starts_with_its_own_lyrics_and_art(project, style):  # noqa: F811
    project.data["style"] = style
    folder = create_video(project, vertical=False, run=fake_init)
    assert "<span" not in (folder / "compositions/captions.html").read_text()          # la letra no sale dos veces
    assert style in (folder / "arte/build.py").read_text()
    (folder / "arte/mundo.js").write_text("// mío")
    create_video(project, vertical=False, run=fake_init)
    write_captions(project, False)
    assert (folder / "arte/mundo.js").read_text() == "// mío"


@pytest.mark.skipif(not shutil.which("node"), reason="sin node")
@pytest.mark.parametrize("style", OWN)
def test_every_kit_loads_and_is_repeatable(project, style, tmp_path):  # noqa: F811
    folder = tmp_path / "salida"
    (folder / "compositions").mkdir(parents=True)
    source = tmp_path / "mundo.js"
    source.write_text(movie(json.loads(project.lyrics_json.read_text()), style, 0, 2) + 'const CLAVES = ["hola"];')
    Film("mundo", style, source, 1, .5, project.root).write(folder)
    page = (folder / "compositions/mundo.html").read_text()
    assert not re.search(r"Math\.random|Date\.now|performance\.now", page)
    assert "reloj = { t: 0.5 }" in page and jumps(folder / "compositions/mundo.html", 1.5, .5) == []


def test_every_listed_scene_exists_in_its_kit():
    for key in OWN:
        code = (KITS / f"{key}.js").read_text()
        assert all(re.search(rf"\b{scene}\b\s*[:(]", code) for scene in STYLES[key]["scenes"]), key


@pytest.mark.skipif(not shutil.which("node"), reason="sin node")
def test_engraving_plates_draw_with_their_options_and_never_leak_colors(project, tmp_path):  # noqa: F811
    folder = tmp_path / "salida"
    (folder / "compositions").mkdir(parents=True)
    scenes = STYLES["grabado"]["scenes"]
    takes = [{"a": i, "z": i + 1, "escena": s, "rayos": [i + .2], "cierra": i + .3, "color": {"golpe": "#112233"}, "titulo": [["HOLA", i, i + 1, True]]} for i, s in enumerate(scenes)]
    source = tmp_path / "mundo.js"
    source.write_text(f"const TOMAS = {json.dumps(takes)};")
    Film("mundo", "grabado", source, len(takes), 0, project.root).write(folder)
    assert jumps(folder / "compositions/mundo.html", len(takes), 0) == []


def test_style_command_saves_and_refuses_after_the_video_exists(project, capsys):  # noqa: F811
    root = str(project.root)
    assert main(["style", root]) == 0 and "-> bedoy (default)" in capsys.readouterr().out
    assert main(["style", root, "grabado"]) == 0 and Project.load(root).data["style"] == "grabado"
    assert main(["style", root, "acuarela"]) == 2
    create_video(Project.load(root), vertical=False, run=fake_init)
    assert main(["style", root, "pintura"]) == 2 and Project.load(root).data["style"] == "grabado"


def test_sample_never_touches_the_song_or_its_video(project):  # noqa: F811
    before = (project.root / "project.json").read_text()

    def run(argv, **kwargs):
        if "render" not in argv:
            return fake_init(argv, **kwargs)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=red:s=64x64:d=1", argv[-1]], check=True)
        return SimpleNamespace(returncode=0)

    out = sample(project, "tipografia", .5, 1, run)
    assert out == project.root / "muestras/tipografia.mp4" and out.exists() and not (project.root / "video").exists()
    assert (project.root / "project.json").read_text() == before and 'data-duration="1"' in (project.root / "muestras/tipografia/index.html").read_text()
    with pytest.raises(UserError, match="no cabe"):
        sample(project, "tipografia", 1.5, 20, run)
    with pytest.raises(UserError, match="a mano"):
        sample(project, "bedoy", 0, 1, run)


@pytest.mark.skipif(not shutil.which("node"), reason="sin node")
def test_a_drawing_error_is_reported_with_its_second(project, tmp_path):  # noqa: F811
    folder = tmp_path / "salida"
    (folder / "compositions").mkdir(parents=True)
    source = tmp_path / "mundo.js"
    source.write_text('const TOMAS = [{ a: 0, z: 2, escena: "ojo" }, { a: 2, z: 4, escena: "noexiste" }];')
    film = Film("mundo", "grabado", source, 4, 0, project.root)
    with pytest.raises(SystemExit, match=r"segundo 2\b.*noexiste"):
        film.write(folder)
        jumps(folder / "compositions/mundo.html", 4)


def test_a_project_opened_with_a_relative_path_gets_a_full_one(project, monkeypatch):  # noqa: F811
    monkeypatch.chdir(project.root)
    assert Project.load(".").root == project.root.resolve()


def test_the_road_scenes_accept_every_option(project, tmp_path):  # noqa: F811
    road = ["camino", "coche", "asiento", "banca", "espejo"]
    assert set(road) <= set(STYLES["cine-3d"]["scenes"])
    takes = [{"a": i, "z": i + 1, "escena": s, "rayos": [i + .2], "hora": [0, 1], "vel": 9, "lobo": [6, 2], "cartas": 1, "arena": 1, "foto": 1, "titulo": [["HOLA", i, i + 1, True]]} for i, s in enumerate(road)]
    film = tmp_path / "mundo.js"
    film.write_text("const TOMAS = " + json.dumps(takes) + ";")
    code = Film("mundo", "cine-3d", film, 4, 0, project.root).script(tmp_path)
    for name in ("uHora", "uSobre", "uLobo", "uCartas", "uArena", "uFoto"):
        assert code.count(name) >= 2, name
