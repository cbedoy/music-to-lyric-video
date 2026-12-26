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


# ---------- vertical ----------
def inside(page, expression):
    """Evalúa una expresión dentro de la película ya escrita, con un lienzo falso donde cada letra mide 100."""
    code = """const fs = require("fs"), text = fs.readFileSync(process.argv[1], "utf8");
    const fake = new Proxy({}, { get: (o, k) => k in o ? o[k] : k === "measureText" ? s => ({ width: 100 * s.length }) : () => ({ addColorStop() {}, data: [] }), set: (o, k, v) => (o[k] = v, true) });
    const document = { getElementById: () => ({ getContext: () => fake }), createElement: () => ({ getContext: () => fake }) };
    const movie = text.slice(text.indexOf("const AUDIO"), text.indexOf("/* reloj */"));
    console.log(JSON.stringify(new Function("document", movie + "; return " + process.argv[2])(document)));"""
    run = subprocess.run(["node", "-e", code, str(page), expression], capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    return json.loads(run.stdout)


def filmed(project, style, takes, tall, tmp_path, extra=""):  # noqa: F811
    folder = tmp_path / ("video-vertical" if tall else "video")
    (folder / "compositions").mkdir(parents=True, exist_ok=True)
    (folder / "arte").mkdir(exist_ok=True)
    source = folder / "arte/mundo.js"
    source.write_text(f"const TOMAS = {json.dumps(takes)};{extra}")
    Film("mundo", style, source, len(takes), 0, project.root).write(folder)
    return folder / "compositions/mundo.html"


@pytest.mark.skipif(not shutil.which("node"), reason="sin node")
@pytest.mark.parametrize("style", OWN)
def test_every_scene_draws_in_vertical(project, style, tmp_path):  # noqa: F811
    takes = [{"a": i, "z": i + 1, "escena": s, "rayos": [i + .2], "titulo": [["HOLA", i, i + 1, True]]} for i, s in enumerate(STYLES[style]["scenes"])]
    page = filmed(project, style, takes, True, tmp_path)
    assert "TALLA = [1080, 1920]" in page.read_text()
    assert jumps(page, len(takes), 0) == []


@pytest.mark.skipif(not shutil.which("node"), reason="sin node")
def test_one_movie_serves_both_shapes(project, tmp_path):  # noqa: F811
    take = [{"a": 0, "z": 2, "escena": "ojo", "cam": [1, 1, 1], "sitio": [0, 0, .5, .5], "fondo": 2, "alto": {"cam": [0, .3, .5]}}]
    wide = inside(filmed(project, "grabado", take, False, tmp_path), "toma(1)")
    tall = inside(filmed(project, "grabado", take, True, tmp_path), "toma(1)")
    assert wide["cam"] == [1, 1, 1] and wide["sitio"] == [0, 0, .5, .5]
    # el encuadre horizontal no sirve en vertical: se ignora, y `alto` pone el suyo; lo demás se comparte
    assert tall["cam"] == [0, .3, .5] and "sitio" not in tall and tall["fondo"] == 2


@pytest.mark.skipif(not shutil.which("node"), reason="sin node")
def test_vertical_lyrics_use_the_rows_that_make_them_biggest(project, tmp_path):  # noqa: F811
    words = 'const PRUEBA = "UNA FRASE LARGA PARA PROBAR EL CUADRO".split(" ").map((w, i) => [w, i, i + 1, 0]);'
    take = [{"a": 0, "z": 2, "escena": "cuarto"}]
    rows = lambda page, box: inside(page, f"acomoda(PRUEBA, {box}, r => r.reduce((s, w) => s + 100 * w[0].length + 56, -56), 215).filas.length")  # noqa: E731
    wide, tall = (filmed(project, "cine-3d", take, t, tmp_path, words) for t in (False, True))
    assert rows(wide, "2048, 1024") == 3 and rows(tall, "1536, 1536") > 3 and rows(tall, "1536, 400") < 3


def test_the_vertical_video_starts_from_the_same_movie(project):  # noqa: F811
    root = project.root
    assert main(["style", str(root), "grabado"]) == 0
    create_video(Project.load(root), vertical=False, run=fake_init)
    movie_js = root / "video/arte/mundo.js"
    movie_js.write_text(movie_js.read_text() + "// mis cambios\n")
    create_video(Project.load(root), vertical=True, run=fake_init)
    copied = root / "video-vertical/arte"
    assert "// mis cambios" in (copied / "mundo.js").read_text() and (copied / "build.py").exists()
    (copied / "mundo.js").write_text("// solo vertical\n")
    create_video(Project.load(root), vertical=True, run=fake_init)
    assert (copied / "mundo.js").read_text() == "// solo vertical\n"


def test_sample_in_vertical_is_kept_apart(project):  # noqa: F811
    seen = []

    def run(argv, **kwargs):
        seen.append(argv)
        if "render" not in argv:
            return fake_init(argv, **kwargs)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=red:s=64x64:d=1", argv[-1]], check=True)
        return SimpleNamespace(returncode=0)

    out = sample(project, "tipografia", .5, 1, run, vertical=True)
    folder = project.root / "muestras/tipografia-vertical"
    assert out == project.root / "muestras/tipografia-vertical.mp4" and "portrait" in seen[0]
    assert "TALLA = [1080, 1920]" in (folder / "compositions/mundo.html").read_text()
    assert 'data-width="1080"' in (folder / "compositions/signature.html").read_text()
