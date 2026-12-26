"""Arte propio: cada canción diseña su aspecto, se compara con los anteriores y se ve en imágenes fijas antes de animar."""
import json
import re
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_captions import fake_init, project  # noqa: F401

from lyricvideo import unique
from lyricvideo.cli import main
from lyricvideo.project import Project, UserError
from lyricvideo.styles import Film, chosen, sample
from lyricvideo.unique import choose, clashes, looks, read_look, sketch
from lyricvideo.video import create_video

LOOK = {"idea": "esperar a quien no llega", "material": "semáforo de avenida con vidrios pintados", "composicion": "columna angosta a la derecha", "letra": "sombra que cae en el asfalto",
        "paleta": ["#204a20", "#f07020", "#c0e0ff"], "luz": "tres focos que alternan", "camara": "frontal, sin moverse", "movimiento": "cambia con el tránsito"}
MOVIE = 'function dibuja(t) { g.fillStyle = "#111"; g.fillRect(0, 0, W, H); const f = frase(t); if (f) g.fillText(f.w[0][0], 9, 9); }'
needs_node = pytest.mark.skipif(not shutil.which("node"), reason="sin node")


@pytest.fixture
def song(project):  # noqa: F811
    """Una canción sin estilo elegido, como queda después de `lyrics`."""
    project.data.pop("style", None)
    project.save()
    return project


@pytest.fixture
def shots(monkeypatch, tmp_path):
    """Saca cuadros sin abrir Chrome."""
    def fake(folder, times):
        out = []
        for n, _ in enumerate(times):
            out.append(tmp_path / f"cuadro-{n}.png")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=red:s=192x108", "-frames:v", "1", str(out[-1])], check=True)
        return out
    monkeypatch.setattr(unique, "snapshots", fake)


def propose(project, name, look=LOOK, movie=MOVIE):  # noqa: F811
    folder = project.root / "bocetos" / name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "arte.json").write_text(json.dumps(look))
    (folder / "mundo.js").write_text(movie)
    return folder


def neighbor(project, name, look=None, **data):  # noqa: F811
    root = project.root.parent / name
    (root / "video/arte").mkdir(parents=True)
    (root / "project.json").write_text(json.dumps({"title": name, **data}))
    if look:
        (root / "video/arte/arte.json").write_text(json.dumps(look))


# ---------- qué estilo tiene una canción ----------
def test_a_new_song_gets_its_own_art_and_an_old_video_stays_in_bedoy(song):
    assert chosen(song) == "propio"
    (song.root / "video").mkdir()
    assert chosen(song) == "bedoy"
    song.data["style"] = "grabado"
    assert chosen(song) == "grabado"


def test_no_video_starts_before_someone_chose_a_look(song):
    with pytest.raises(UserError, match="sketch"):
        create_video(song, vertical=False, run=fake_init)
    assert not (song.root / "video").exists()


# ---------- comparar ----------
def test_the_same_material_is_a_repeat_even_with_other_words_and_colors():
    other = {"material": "Vidrios pintados de un semáforo", "composicion": "una sola figura", "letra": "abajo", "paleta": ["#ff0000"], "luz": "noche", "camara": "vuela", "movimiento": "lento"}
    assert "material" in clashes(LOOK, other)


def test_three_shared_traits_are_a_repeat_and_two_are_not():
    base = {"material": "lana tejida", "composicion": "otra cosa", "letra": "bordada", "paleta": ["#00ff00"], "luz": "sol duro", "camara": "vuela", "movimiento": "lento"}
    assert clashes(LOOK, {**base, "paleta": ["#224820", "#ee7428", "#c4e0f8"], "camara": "frontal"}) == []
    assert set(clashes(LOOK, {**base, "paleta": ["#224820", "#ee7428", "#c4e0f8"], "camara": "frontal", "luz": "focos que alternan"})) == {"paleta", "camara", "luz"}


def test_earlier_songs_count_with_and_without_their_own_file(song):
    neighbor(song, "con-ficha", LOOK, style="propio")
    neighbor(song, "vieja", style="grabado", track="DiG iT")
    neighbor(song, "mas-vieja")
    found = {one["name"]: one["look"]["material"] for one in looks(song)}
    assert found["con-ficha"] == LOOK["material"]
    assert "tinta" in found["DiG iT"] and "siluetas" in found["mas-vieja"]
    assert any("estudio" in name for name in found)                 # los del estudio tampoco se copian


def test_the_published_examples_cannot_be_copied(song):
    for file in (Path(__file__).parents[1] / "examples").glob("*/arte.json"):
        assert any(clashes(read_look(file), one["look"]) for one in looks(song)), file


def test_two_proposals_for_one_song_cannot_look_alike(song):
    propose(song, "uno")
    propose(song, "dos")
    assert [one["name"] for one in looks(song, "dos") if "uno" in one["name"]]
    assert not [one["name"] for one in looks(song, "uno") if "uno" in one["name"]]


# ---------- bocetos ----------
def test_a_new_sketch_starts_empty_and_is_never_overwritten(song, shots):
    folder, image = sketch(song, "tablero", run=fake_init)
    assert image is None and set(json.loads((folder / "arte.json").read_text())) >= set(LOOK)
    with pytest.raises(UserError, match="idea"):                    # la ficha sigue vacía
        sketch(song, "tablero", run=fake_init)
    (folder / "arte.json").write_text(json.dumps(LOOK))
    with pytest.raises(UserError, match="borrador"):                # el dibujo sigue siendo el de arranque
        sketch(song, "tablero", run=fake_init)
    assert json.loads((folder / "arte.json").read_text()) == LOOK


@needs_node
def test_a_sketch_makes_a_sheet_and_compares_the_proposals(song, shots):
    propose(song, "uno")
    propose(song, "dos", {**LOOK, "material": "arcilla húmeda", "composicion": "abajo", "letra": "bordada", "paleta": ["#00ff00"], "luz": "sol duro", "camara": "vuela", "movimiento": "lento"})
    _, one = sketch(song, "uno", [.5, 1], run=fake_init)
    assert one == song.root / "bocetos/uno.jpg" and one.stat().st_size and not (song.root / "bocetos/comparacion.jpg").exists()
    sketch(song, "dos", [.5, 1], run=fake_init)
    assert (song.root / "bocetos/comparacion.jpg").stat().st_size
    assert not (song.root / "video").exists()


@needs_node
def test_a_repeated_look_is_refused_unless_the_person_wants_it(song, shots):
    neighbor(song, "anterior", LOOK, style="propio", track="La Anterior")
    propose(song, "uno")
    with pytest.raises(UserError, match="La Anterior.*material"):
        sketch(song, "uno", [1], run=fake_init)
    assert sketch(song, "uno", [1], run=fake_init, repeat=True)[1].exists()


@pytest.mark.parametrize("bad", ["../fuera", "a/b", "", ".oculto", "Con Espacios"])
def test_a_sketch_name_stays_inside_its_folder(song, bad):
    with pytest.raises(UserError, match="nombre"):
        sketch(song, bad, run=fake_init)


@pytest.mark.parametrize("broken, word", [({"paleta": ["rojo"]}, "paleta"), ({"paleta": "#fff"}, "paleta"), ({"luz": "  "}, "luz"), ({"fuentes": [["X"]]}, "fuentes")])
def test_a_broken_file_is_explained(song, broken, word):
    propose(song, "uno", {**LOOK, **broken})
    with pytest.raises(UserError, match=word):
        sketch(song, "uno", run=fake_init)


# ---------- elegir y hacer el video ----------
@needs_node
def test_the_chosen_sketch_becomes_the_video(song, shots):
    propose(song, "uno")
    with pytest.raises(UserError, match="imagen"):                  # nadie lo ha visto
        choose(song, "uno")
    sketch(song, "uno", [1], run=fake_init)
    assert main(["style", str(song.root), "propio", "--sketch", "uno"]) == 0
    folder = create_video(Project.load(song.root), vertical=False, run=fake_init)
    assert (folder / "arte/mundo.js").read_text() == MOVIE and json.loads((folder / "arte/arte.json").read_text()) == LOOK
    assert "propio" in (folder / "arte/build.py").read_text() and "<span" not in (folder / "compositions/captions.html").read_text()
    assert json.loads((folder / "captions.style.json").read_text())["mode"] == "art"
    tall = create_video(Project.load(song.root), vertical=True, run=fake_init)
    assert (tall / "arte/mundo.js").read_text() == MOVIE
    assert main(["style", str(song.root), "propio", "--sketch", "otro"]) == 2 and main(["style", str(song.root), "pintura"]) == 2


def test_style_propio_needs_a_sketch_and_only_propio_takes_one(song, capsys):
    assert main(["style", str(song.root), "propio"]) == 2 and "--sketch" in capsys.readouterr().err
    assert main(["style", str(song.root), "pintura", "--sketch", "uno"]) == 2
    assert main(["style", str(song.root)]) == 0 and "-> propio (default)" in capsys.readouterr().out


@needs_node
def test_a_sample_of_the_chosen_look_uses_its_own_code(song, shots):
    def run(argv, **kwargs):
        if "render" not in argv:
            return fake_init(argv, **kwargs)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=red:s=64x64:d=1", argv[-1]], check=True)
        return SimpleNamespace(returncode=0)
    with pytest.raises(UserError, match="sketch"):
        sample(song, "propio", 0, 1, run)
    propose(song, "uno")
    sketch(song, "uno", [1], run=fake_init)
    choose(song, "uno")
    assert sample(song, "propio", 0, 1, run).exists()
    assert "g.fillText(f.w[0][0], 9, 9)" in (song.root / "muestras/propio/compositions/mundo.html").read_text()


@needs_node
def test_own_art_can_define_its_scene_state_and_its_fonts(song, tmp_path):
    folder = propose(song, "uno", {**LOOK, "fuentes": [["Oswald", 700], ["Mia", 400, "mia.woff2"]]}, "const escena = t => ({ x: t });\n" + MOVIE)
    (folder / "mia.woff2").write_bytes(b"x")
    out = tmp_path / "salida"
    (out / "compositions").mkdir(parents=True)
    Film("mundo", "propio", folder / "mundo.js", 1, 0, song.root, vertical=True).write(out)
    page = (out / "compositions/mundo.html").read_text()
    assert len(re.findall(r"const escena\b", page)) == 1 and "TALLA = [1080, 1920]" in page
    assert "url('assets/fonts/mia.woff2')" in page and (out / "assets/fonts/mia.woff2").read_bytes() == b"x" and "Oswald" in page


@needs_node
def test_free_art_may_use_other_drawing_tools_of_the_browser(song, shots):
    propose(song, "uno", movie="const p = new Path2D(); p.arc(9, 9, 9, 0, 7); const im = new ImageData(2, 2), z = new OffscreenCanvas(9, 9).getContext('2d'), m = new DOMMatrix();" + MOVIE + " function pinta() { g.fill(p); }")
    assert sketch(song, "uno", [1], run=fake_init)[1].exists()
