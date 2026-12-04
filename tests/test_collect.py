import json
import os
from pathlib import Path

import pytest

from collect_files_plus.collector import Options, analyze, collect
from collect_files_plus.plugins import PluginRoot
from collect_files_plus.project import AepProject
from helpers import DATA, env_for, files_under, make_fx_project, make_plugin_tree, make_project, make_ttf


def _comp_ids(aep, *names):
    return [c.id for c in aep.comps if c.name in names]


def test_footage_fonts_relink_reduce(tmp_path: Path):
    proj = make_project(tmp_path)
    fonts = tmp_path / "fonts"
    make_ttf(fonts / "Myriad.ttf", "Myriad Pro", "Regular", "MyriadPro-Regular")
    aep = AepProject(proj)
    opt = Options(dest_dir=tmp_path / "out", comp_ids=_comp_ids(aep, "Main"), reduce_project=True)
    an = analyze(aep, opt, env_for(tmp_path, font_dirs=[fonts]))
    res = collect(an)

    assert res.saved_ok, res.validation_error
    assert res.dest_root == tmp_path / "out" / "Proyek Saya_Collected"
    assert res.reduced == 2           # comp template + music.wav
    files = files_under(res.dest_root)
    for f in ["(Backup)/Proyek Saya.aep", "(Fonts)/Myriad.ttf", "(Footage)/logo.png",
              "(Footage)/logo (2).png", "(Footage)/shot_[0001-0005].png/shot_0001.png",
              "(Footage)/shot_[0001-0005].png/shot_0005.png", "Proyek Saya.aep", "Proyek Saya_report.txt"]:
        assert f in files, f
    # semua item di luar folder panel Project: langsung di (Footage); nama kembar diberi akhiran
    assert (res.dest_root / "(Footage)" / "logo (2).png").read_bytes() == \
        (tmp_path / "src" / "Other" / "logo.png").read_bytes()
    assert not any("music.wav" in f for f in files)

    out = AepProject(res.project_out)
    assert {c.name for c in out.comps} == {"Main", "Precomp Logo"}
    paths = {Path(r.path).name: r.path for r in out.footage()}
    assert paths["logo.png"].startswith(str(res.dest_root))
    assert paths["shot_0001.png"] == str(res.dest_root / "(Footage)" / "shot_[0001-0005].png" / "shot_0001.png")
    assert paths["missing.png"] == str(tmp_path / "src" / "Gone" / "missing.png")  # hilang: tidak diubah

    # hitungan path relatif terisi untuk lokasi project baru
    from py_aep.binary.utils import find_by_list_type, find_by_type
    for ref in out.footage():
        als2 = find_by_list_type(chunks=ref.source._pin.chunks, list_type="Als2")
        data = json.loads(find_by_type(chunks=als2.chunks, chunk_type="alas").value)
        assert data["ascendcount_base"] >= 0 and data["ascendcount_target"] >= 0

    report = res.report.read_text(encoding="utf-8")
    assert "[HILANG]" in report and "missing.png" in report
    assert "Reduce Project: 2 item" in report
    assert "[OK]      MyriadPro-Regular" in report
    # project asli tidak berubah
    orig = AepProject(proj)
    assert len(orig.comps) == 3
    assert all(not r.path.startswith(str(tmp_path / "out")) for r in orig.footage())


def test_all_comps_collects_everything(tmp_path: Path):
    aep = AepProject(make_project(tmp_path))
    an = analyze(aep, Options(dest_dir=tmp_path / "out"), env_for(tmp_path))
    res = collect(an)
    assert res.saved_ok
    assert "(Footage)/music.wav" in files_under(res.dest_root)
    assert len(AepProject(res.project_out).comps) == 3


def test_footage_follows_project_panel_folders(tmp_path: Path):
    """(Footage) disusun seperti folder di panel Project (seperti Collect Files di AE)."""
    from helpers import make_binned_project
    proj = make_binned_project(tmp_path)
    aep = AepProject(proj)
    an = analyze(aep, Options(dest_dir=tmp_path / "out"), env_for(tmp_path))
    res = collect(an)
    assert res.saved_ok, res.validation_error
    foot = res.dest_root / "(Footage)"
    files = [f[len("(Footage)/"):] for f in files_under(res.dest_root) if f.startswith("(Footage)/")]
    assert sorted(files) == sorted([
        "Assets/Logos_ 1_2/logo.png",
        "Assets/Logos_ 1_2/logo_small.png",                  # proxy ikut folder item-nya
        "Renders/a_[0001-0003].png/a_0001.png", "Renders/a_[0001-0003].png/a_0002.png",
        "Renders/a_[0001-0003].png/a_0003.png",
        "Renders/b_[0001-0003].png/b_0001.png", "Renders/b_[0001-0003].png/b_0002.png",
        "Renders/b_[0001-0003].png/b_0003.png",               # 2 sequence dari 1 folder: terpisah
        "Renders/shot_[0001-0002].png/shot_0001.png", "Renders/shot_[0001-0002].png/shot_0002.png",
        "Renders/shot_[0001-0002].png (2)/shot_0001.png", "Renders/shot_[0001-0002].png (2)/shot_0002.png",
        "Audio/music.wav", "Audio/music (2).wav",             # 2 folder "Audio" digabung
        "_CON/note.png",
        "logo.png",                                           # item di luar folder
    ])
    src = tmp_path / "src"
    assert (foot / "Audio" / "music (2).wav").read_bytes() == (src / "Music2" / "music.wav").read_bytes()
    assert (foot / "Renders" / "shot_[0001-0002].png (2)" / "shot_0001.png").read_bytes() == \
        (src / "R2" / "shot_0001.png").read_bytes()

    # project hasil menunjuk ke file-file itu
    out = AepProject(res.project_out)
    got = sorted(os.path.relpath(r.path, foot).replace(os.sep, "/") for r in out.footage())
    assert got == sorted([
        "Assets/Logos_ 1_2/logo.png", "Assets/Logos_ 1_2/logo_small.png",
        "Renders/a_[0001-0003].png/a_0001.png", "Renders/b_[0001-0003].png/b_0001.png",
        "Renders/shot_[0001-0002].png/shot_0001.png", "Renders/shot_[0001-0002].png (2)/shot_0001.png",
        "Audio/music.wav", "Audio/music (2).wav", "_CON/note.png", "logo.png"])
    assert "(disimpan sebagai music (2).wav)" in res.report.read_text(encoding="utf-8")


def test_safe_names_and_layout():
    from collect_files_plus.collector import FootageLayout, safe_name
    assert safe_name('Klip: "A/B"?') == "Klip_ _A_B__"
    assert safe_name("  Akhir titik.. ") == "Akhir titik"
    assert safe_name("nul") == "_nul" and safe_name("COM1.png") == "_COM1.png" and safe_name("...") == "_"
    lay = FootageLayout(Path("F"))
    assert lay.bin_dir(["A", "B"]) == Path("F") / "A" / "B"
    assert lay.bin_dir(["a", "b"]) == Path("F") / "A" / "B"     # beda huruf besar/kecil: folder yang sama
    assert lay.file_name(Path("F"), "A") == "A (2)"              # nama folder sudah dipakai
    assert lay.own_dir(Path("F"), "a") == Path("F") / "a (3)"    # folder sequence tidak berbagi
    assert lay.bin_dir(["A (2)"]) == Path("F") / "A (2) (2)"     # "A (2)" sudah dipakai file
    assert lay.file_name(Path("F") / "A", "x.png") == "x.png"
    assert lay.file_name(Path("F") / "a", "X.PNG") == "X (2).PNG"


def test_report_files_can_be_turned_off(tmp_path: Path):
    """Opsi "File laporan" mati: _report.txt dan daftar efek .csv tidak ditulis, sisanya tetap."""
    from helpers import make_fx_project
    aep = AepProject(make_fx_project(tmp_path))
    an = analyze(aep, Options(dest_dir=tmp_path / "on"), env_for(tmp_path))
    res = collect(an)
    assert res.report is not None and res.report.is_file()
    assert res.csv is not None and res.csv.is_file()

    an = analyze(aep, Options(dest_dir=tmp_path / "off", write_report=False), env_for(tmp_path))
    res = collect(an)
    assert res.report is None and res.csv is None
    files = files_under(res.dest_root)
    assert not [f for f in files if f.endswith((".txt", ".csv"))], files
    assert res.project_out is not None and res.project_out.is_file()


def test_second_run_uses_new_folder(tmp_path: Path):
    proj = make_project(tmp_path)
    for expected in ("Proyek Saya_Collected", "Proyek Saya_Collected (2)"):
        an = analyze(AepProject(proj), Options(dest_dir=tmp_path / "out"), env_for(tmp_path))
        assert collect(an).dest_root.name == expected


def test_plugins_only_used_files(tmp_path: Path):
    mc = make_plugin_tree(tmp_path)
    aep = AepProject(make_fx_project(tmp_path))
    env = env_for(tmp_path, plugin_roots=[PluginRoot(mc, "MediaCore", 1)])
    an = analyze(aep, Options(dest_dir=tmp_path / "out"), env)
    labels = sorted(cd.label for cd in an.candidates)
    assert labels == ["MediaCore/BorisFX/Continuum/BCC_Blur.aex", "MediaCore/Deep Glow.aex",
                      "MediaCore/VendorA/Kaca.aex"]
    blur = [cd for cd in an.candidates if cd.label.endswith("BCC_Blur.aex")][0]
    assert blur.others == 1 and blur.selected
    res = collect(an)
    plugins = [f for f in files_under(res.dest_root) if f.startswith("(Plugins)/")]
    assert plugins == ["(Plugins)/MediaCore/BorisFX/Continuum/BCC_Blur.aex",
                       "(Plugins)/MediaCore/Deep Glow.aex",
                       "(Plugins)/MediaCore/VendorA/Kaca.aex"]
    # tidak ada footage yang berubah -> .aep asli dicopy apa adanya, tanpa cadangan
    assert res.backup is None
    assert res.project_out.read_bytes() == aep.path.read_bytes()
    report = res.report.read_text(encoding="utf-8")
    assert "[OK] BCC Directional Blur  [match name: BCC Directional Blr]" in report
    assert "nama di layer : Slider Control" in report
    assert "[OK, CEK MANUAL] A_kaca Effect" in report or "[OK, CEK MANUAL]" in report
    assert "file ini juga berisi 1 efek lain" in report
    assert res.csv.read_bytes()[:2] == b"\xff\xfe"


def test_support_files_and_unchecked(tmp_path: Path):
    mc = make_plugin_tree(tmp_path)
    aep = AepProject(make_fx_project(tmp_path))
    env = env_for(tmp_path, plugin_roots=[PluginRoot(mc, "MediaCore", 1)])
    an = analyze(aep, Options(dest_dir=tmp_path / "out", support_files=True), env)
    for cd in an.candidates:
        if cd.label.endswith("Kaca.aex"):
            cd.selected = False
    res = collect(an)
    files = files_under(res.dest_root)
    assert "(Plugins)/MediaCore/BorisFX/Continuum/bcc_core.dll" in files
    assert "(Plugins)/MediaCore/Deep Glow/presets.dat" in files
    for bad in ["BCC_Lens.aex", "huge.dat", "random_other_vendor.dll", "Unused.aex", "Kaca.aex"]:
        assert not any(f.endswith(bad) for f in files), bad
    assert "[TIDAK DICOPY]" in res.report.read_text(encoding="utf-8")


def test_disabled_effects_skipped(tmp_path: Path):
    import py_aep
    app = py_aep.parse(str(DATA / "Layer-01.aep"))
    fill = None
    for comp in app.project.compositions:
        for layer in comp.layers:
            for e in layer.effects:
                if e.match_name == "ADBE Fill":
                    fill = e
    assert fill is not None
    fill.enabled = False
    src = tmp_path / "off.aep"
    app.project.save(str(src))
    aep = AepProject(src)
    an = analyze(aep, Options(dest_dir=tmp_path / "o1"), env_for(tmp_path))
    assert [e.match_name for e in an.disabled_only] == ["ADBE Fill"]
    assert all(e.match_name != "ADBE Fill" for e in an.effects)
    an2 = analyze(AepProject(src), Options(dest_dir=tmp_path / "o2", skip_disabled=False), env_for(tmp_path))
    assert any(e.match_name == "ADBE Fill" for e in an2.effects)


@pytest.mark.parametrize("name", ["Item-01.aep", "Layer-01.aep", "Property-01.aep"])
def test_real_files_end_to_end(tmp_path: Path, name):
    an = analyze(AepProject(DATA / name), Options(dest_dir=tmp_path), env_for(tmp_path))
    res = collect(an)
    assert res.saved_ok and res.report.is_file()
