"""Turun versi ke After Effects 2019: format file, susunan yang sama, dan fitur baru yang diabaikan."""

import struct
from pathlib import Path
from typing import Tuple

import pytest

from collect_files_plus import cli, collector, downgrade as dg
from helpers import env_for, make_project

DATA = Path(__file__).resolve().parent / "data"


def _features_project(root: Path, version: str = "26.0x67") -> Path:
    """Project AE 2026 dengan fitur yang belum ada di AE 2019."""
    import py_aep
    from py_aep.enums import LightType, ParametricMeshType, TrackMatteType

    app = py_aep.new(version)
    folder = app.project.root_folder
    main = folder.add_comp("Main", 1920, 1080, 1.0, 5.0, 25.0)
    main.add_solid([0.1, 0.1, 0.1], "BG", 1920, 1080, 1.0)
    target = main.add_solid([0.0, 0.3, 1.0], "Target", 1920, 1080, 1.0)
    main.add_solid([1.0, 0.0, 0.0], "Middle", 400, 400, 1.0)
    matte = main.add_solid([1.0, 1.0, 1.0], "Matte", 800, 800, 1.0)
    target.set_track_matte(matte, TrackMatteType.ALPHA)          # matte bukan layer tepat di atasnya
    main.add_text("Judul")

    near = folder.add_comp("Near matte", 1920, 1080, 1.0, 5.0, 25.0)
    t2 = near.add_solid([0.0, 0.3, 1.0], "Target", 1920, 1080, 1.0)
    m2 = near.add_solid([1.0, 1.0, 1.0], "Matte", 800, 800, 1.0)
    t2.set_track_matte(m2, TrackMatteType.ALPHA)                 # matte tepat di atasnya: tetap

    adv = folder.add_comp("Advanced", 1920, 1080, 1.0, 5.0, 25.0)
    adv.renderer = "ADBE Calder"
    solid = adv.add_solid([0.8, 0.8, 0.8], "Card", 800, 600, 1.0)
    solid.three_d_layer = True
    env = adv.add_light("Env")
    env.light_type = LightType.ENVIRONMENT
    adv.add_light("Point").light_type = LightType.POINT

    meshes = folder.add_comp("Mesh", 1920, 1080, 1.0, 5.0, 25.0)
    child = meshes.add_solid([1.0, 0.5, 0.0], "Child", 200, 200, 1.0)
    cube = meshes.add_parametric_mesh("Cube", mesh_type=ParametricMeshType.CUBE)
    child.parent = cube

    out = root / "Fitur Baru.aep"
    out.parent.mkdir(parents=True, exist_ok=True)
    app.project.save(str(out))
    return out


def _tree(path: Path):
    chunks, _trailer = dg._load(path.read_bytes())
    return list(dg._walk(chunks))


def test_downgrade_new_features(tmp_path):
    import py_aep
    from py_aep.enums import LightType, TrackMatteType

    src = _features_project(tmp_path)
    before = src.read_bytes()
    res = dg.downgrade(src)
    assert src.read_bytes() == before                          # file asli tidak diubah
    assert res.dst == tmp_path / "Fitur Baru_AE2019.aep" and res.dst.is_file()
    assert res.ok, res.mismatches
    assert res.from_version == "26.0" and (res.comps, res.layers) == (4, 12)
    assert dg.read_version(res.dst.read_bytes()) == (93, 4, "16.0")

    chunks = _tree(res.dst)
    ids = {c.cid for c in chunks}
    assert not ids & {b"mrid", b"pcms", b"PwCs", b"pdvc", b"iide", b"idpc", b"comr", b"ppSn"}
    assert all(len(c.body) == 160 for c in chunks if c.cid == b"ldta")
    assert not any(c.is_list(b"DLay") for c in chunks)
    assert not any(c.cid == b"tdmn" and dg._match_name(c) == b"ADBE Source Options Group" for c in chunks)
    assert not any(c.cid == b"prin" and b"ADBE Calder" in c.body for c in chunks)
    head = next(c for c in chunks if c.cid == b"head")
    assert head.body[4:8] == dg.WORD_2019
    assert next(c for c in chunks if c.cid == b"svap").body[:4] == dg.WORD_2019

    project = py_aep.parse(str(res.dst)).project
    comps = {c.name: c for c in project.compositions}
    main, near = comps["Main"], comps["Near matte"]
    assert [l.name for l in main.layers] == ["Judul", "Matte", "Middle", "Target", "BG"]
    assert main.layers[3].track_matte_type == TrackMatteType.NO_TRACK_MATTE   # dilepas
    assert near.layers[1].track_matte_type == TrackMatteType.ALPHA            # tetap
    assert comps["Advanced"].renderer == "ADBE Advanced 3d"                      # Classic 3D
    lights = [l for l in comps["Advanced"].layers if type(l).__name__ == "LightLayer"]
    assert [l.light_type for l in lights] == [LightType.POINT, LightType.AMBIENT]
    mesh = comps["Mesh"].layers
    assert [type(l).__name__ for l in mesh] == ["ShapeLayer", "AVLayer"]
    assert mesh[1].parent is mesh[0]                                            # parent tetap

    notes = "\n".join(res.ignored)
    for word in ("Track matte", "Main, layer 4", "Advanced 3D", "Environment light", "parametric mesh"):
        assert word in notes, (word, notes)
    assert res.changes["track matte"] == 1 and res.changes["mesh"] == 1
    assert res.changes["environment light"] == 1 and res.changes["renderer"] == 1

    with pytest.raises(dg.DowngradeError, match="sudah bisa dibuka"):     # hasilnya sudah format 2019
        dg.downgrade(res.dst, tmp_path / "lagi.aep")
    lines = dg.summary_lines(res)
    assert lines[0] == "Susunan sama dengan aslinya: 4 comp, 12 layer."
    assert "Diabaikan di After Effects 2019:" in lines


def test_downgrade_collected_style_project(tmp_path):
    """Project biasa (footage, sequence, precomp, teks) dari AE 2025."""
    src = make_project(tmp_path)
    res = dg.downgrade(src, tmp_path / "out" / "hasil.aep")
    assert res.ok and res.ignored == [] and res.dst.is_file()
    assert res.from_version == "25.0" and res.comps == 3


def test_downgrade_sample_files(tmp_path):
    """File asli AE 2019 tidak perlu diturunkan; file AE 2022 (sebelum id matte) bisa."""
    for name in ("Item-01.aep", "Layer-01.aep"):
        with pytest.raises(dg.DowngradeError, match="sudah bisa dibuka"):
            dg.downgrade(DATA / name, tmp_path / name)
    res = dg.downgrade(DATA / "Property-01.aep", tmp_path / "p.aep")
    assert res.ok and res.from_version == "22.1"
    assert dg.read_version(res.dst.read_bytes())[:2] == (93, 4)


def test_tree_round_trip():
    for path in sorted(DATA.glob("*.aep")):
        data = path.read_bytes()
        assert dg._dump(*dg._load(data)) == data, path.name


def test_refuses_bad_input(tmp_path):
    src = make_project(tmp_path)
    with pytest.raises(dg.DowngradeError, match="file asli"):
        dg.downgrade(src, src)
    junk = tmp_path / "bukan.aep"
    junk.write_bytes(b"bukan project After Effects")
    with pytest.raises(dg.DowngradeError, match="bukan file project"):
        dg.downgrade(junk)
    newer = bytearray(src.read_bytes())
    pos = newer.index(b"head") + 8
    newer[pos + 1] = dg.NEWEST_FORMAT + 1
    (tmp_path / "baru.aep").write_bytes(bytes(newer))
    with pytest.raises(dg.DowngradeError, match="lebih baru"):
        dg.downgrade(tmp_path / "baru.aep")
    cut = tmp_path / "putus.aep"
    cut.write_bytes(src.read_bytes()[:5000])
    with pytest.raises(dg.DowngradeError):
        dg.downgrade(cut)


def test_compare_reports_differences(tmp_path):
    import py_aep

    src = make_project(tmp_path)
    app = py_aep.parse(str(src))
    app.project.compositions[0].layers[0].name = "Diganti"
    other = tmp_path / "lain.aep"
    app.project.save(str(other))
    comps, layers, problems = dg.compare(src, other)
    assert comps == 3 and problems and problems[0].startswith("Comp berbeda")
    assert dg.compare(src, src)[2] == []


def test_loose_matte_rule():
    body = bytearray(164)
    body[107] = 1
    body[160:164] = struct.pack(">I", 7)
    assert dg._loose_matte(bytes(body), 5) and not dg._loose_matte(bytes(body), 7)
    body[160:164] = b"\0\0\0\0"                    # tanpa id: cara lama (layer di atasnya)
    assert not dg._loose_matte(bytes(body), 5)
    assert not dg._loose_matte(bytes(body[:160]), 5)


def test_collect_writes_old_copy(tmp_path, monkeypatch):
    from collect_files_plus.report import build_report

    env = env_for(tmp_path)
    monkeypatch.setattr(collector, "Environment", lambda: env)
    from collect_files_plus.project import AepProject
    proj = make_project(tmp_path)
    opt = collector.Options(dest_dir=tmp_path / "hasil", old_copy=True)
    res = collector.collect(collector.analyze(AepProject(proj), opt))
    copy = res.dest_root / "Proyek Saya_AE2019.aep"
    assert res.old_copy is not None and res.old_copy.dst == copy and copy.is_file() and res.old_copy.ok
    assert dg.read_version(copy.read_bytes())[:2] == (93, 4)
    text = res.report.read_text(encoding="utf-8")
    assert "Salinan untuk After Effects 2019: Proyek Saya_AE2019.aep (3 comp" in text
    assert "AE2019" not in "\n".join(build_report(collector.analyze(AepProject(proj), opt)))   # analisa saja

    # project dari AE 2019 sendiri: tidak perlu salinan, hanya catatan
    old = tmp_path / "lama" / "Layer-01.aep"
    old.parent.mkdir()
    old.write_bytes((DATA / "Layer-01.aep").read_bytes())
    opt = collector.Options(dest_dir=tmp_path / "hasil2", old_copy=True, collect_plugins=False,
                            collect_fonts=False)
    res = collector.collect(collector.analyze(AepProject(old), opt))
    assert res.old_copy is None and "sudah bisa dibuka" in res.old_copy_note
    assert not list(res.dest_root.glob("*_AE2019.aep"))
    assert "tidak dibuat" in res.report.read_text(encoding="utf-8")


def test_cli_downgrade(tmp_path, capsys, monkeypatch):
    src = _features_project(tmp_path)
    assert cli.main(["downgrade", str(src)]) == 0
    out = capsys.readouterr().out
    assert (tmp_path / "Fitur Baru_AE2019.aep").is_file()
    assert "Susunan sama dengan aslinya: 4 comp, 12 layer." in out and "Environment light" in out
    target = tmp_path / "lain" / "untuk 2019.aep"
    assert cli.main(["downgrade", str(src), "-o", str(target)]) == 0 and target.is_file()
    assert cli.main(["downgrade", str(DATA / "Layer-01.aep"), "-o", str(tmp_path / "x.aep")]) == 1
    assert "sudah bisa dibuka" in capsys.readouterr().err
    assert cli.main(["downgrade", str(tmp_path / "tidak-ada.aep")]) == 2

    env = env_for(tmp_path)
    monkeypatch.setattr(collector, "Environment", lambda: env)
    proj = make_project(tmp_path / "p")
    assert cli.main(["collect", str(proj), "-o", str(tmp_path / "hasil"), "--all", "--ae2019"]) == 0
    assert (tmp_path / "hasil" / "Proyek Saya_Collected" / "Proyek Saya_AE2019.aep").is_file()
    assert cli.main(["collect", str(proj), "-o", str(tmp_path / "hasil3"), "--all", "--old-copy", "2022"]) == 0
    copy = tmp_path / "hasil3" / "Proyek Saya_Collected" / "Proyek Saya_AE2022.aep"
    assert dg.read_version(copy.read_bytes())[:2] == (93, dg.target(2022).sub)
    assert cli.main(["downgrade", str(src), "--to", "2023"]) == 0
    assert dg.read_version((tmp_path / "Fitur Baru_AE2023.aep").read_bytes())[:2] == (94, dg.target(2023).sub)


def _layers_of(path: Path, comp_name: str):
    import py_aep
    comp = next(c for c in py_aep.parse(str(path)).project.compositions if c.name == comp_name)
    return list(comp.layers)


@pytest.mark.parametrize("year", dg.YEARS)
def test_downgrade_every_version(tmp_path, year):
    """Setiap versi tujuan: penanda versi, susunan sama, dan hanya fitur yang belum ada di versi itu
    yang diubah."""
    from py_aep.enums import LightType, TrackMatteType

    src = _features_project(tmp_path)
    res = dg.downgrade(src, year=year)
    tgt = dg.target(year)
    assert res.ok, res.mismatches
    assert res.year == year and res.dst.name == "Fitur Baru_AE%d.aep" % year
    fmt, sub, version = dg.read_version(res.dst.read_bytes())
    assert (fmt, sub) == (tgt.fmt, tgt.sub) and version == "%d.0" % tgt.major
    chunks = _tree(res.dst)
    ids = {c.cid for c in chunks}
    lengths = {len(c.body) for c in chunks if c.cid == b"ldta"}
    assert lengths == ({160} if year <= 2022 else {164})
    assert (b"mrid" in ids) == (year >= 2020)
    assert (b"pcms" in ids) == (year >= 2022)
    assert (b"pdvc" in ids) == (year >= 2023)
    assert (b"iide" in ids) == (year >= 2022)
    renderer = "ADBE Calder" if year >= 2024 else "ADBE Advanced 3d"
    comps = {c.name: c for c in __import__("py_aep").parse(str(res.dst)).project.compositions}
    assert comps["Advanced"].renderer == renderer
    lights = [l.light_type for l in _layers_of(res.dst, "Advanced") if type(l).__name__ == "LightLayer"]
    assert lights == [LightType.POINT, LightType.ENVIRONMENT if year >= 2024 else LightType.AMBIENT]
    kinds = [type(l).__name__ for l in _layers_of(res.dst, "Mesh")]
    assert kinds[0] == "ShapeLayer"                       # mesh: AE 2026 saja, semua tujuan <= 2025
    matte = _layers_of(res.dst, "Main")[3].track_matte_type
    assert matte == (TrackMatteType.ALPHA if year >= 2023 else TrackMatteType.NO_TRACK_MATTE)
    notes = "\n".join(res.ignored)
    assert ("Track matte" in notes) == (year <= 2022)
    assert ("Advanced 3D" in notes) == (year <= 2023)
    assert "parametric mesh" in notes
    assert dg.summary_lines(res)[-len(res.ignored) - 1] == "Diabaikan di After Effects %d:" % year


def test_downgrade_refuses_same_or_newer_target(tmp_path):
    src = make_project(tmp_path)                                # AE 2025
    with pytest.raises(dg.DowngradeError, match="sudah bisa dibuka di After Effects 2025"):
        dg.downgrade(src, year=2025)
    with pytest.raises(dg.DowngradeError, match="tidak dikenal"):
        dg.downgrade(src, year=2018)
    res = dg.downgrade(src, year=2024)
    with pytest.raises(dg.DowngradeError, match="sudah bisa dibuka di After Effects 2024"):
        dg.downgrade(res.dst, tmp_path / "lagi.aep", year=2024)
    assert dg.downgrade(res.dst, tmp_path / "lagi.aep", year=2021).ok   # dari hasil 2024 ke 2021
    assert dg.default_name(Path("a/b/Proyek.aep"), 2022) == "Proyek_AE2022.aep"
    assert dg.year_of(18) == 2021 and dg.year_of(25) == 2025 and dg.year_of(16) == 2019


def test_downgrade_many(tmp_path):
    from collect_files_plus.batch import downgrade_many

    a = make_project(tmp_path / "a")
    b = make_project(tmp_path / "b")                            # nama file sama dari folder lain
    old = tmp_path / "Layer-01.aep"
    old.write_bytes((DATA / "Layer-01.aep").read_bytes())
    seen = []
    run = downgrade_many([a, b, old, tmp_path / "hilang.aep"], tmp_path / "out", 2021,
                         on_item=lambda i, it: seen.append((i, it.status)))
    assert [it.status for it in run.items] == ["ok", "ok", "dilewati", "gagal"]
    assert [it.result_name for it in run.items[:2]] == ["Proyek Saya_AE2021.aep", "Proyek Saya_AE2021 (2).aep"]
    assert "sudah bisa dibuka" in run.items[2].status_text
    assert (tmp_path / "out" / "Proyek Saya_AE2021 (2).aep").is_file()
    assert run.kind == "downgrade" and (0, "jalan") in seen and (3, "gagal") in seen



def _psd_project(root: Path) -> Tuple[Path, Path]:
    """Project AE 2025 dengan satu footage PSD yang berisi info compositor (blok cinf)."""
    import py_aep
    from py_aep import ImportOptions
    from test_psdfix import BLOCKS, make_psd

    psd = make_psd(root / "Art" / "Frame 3.psd", BLOCKS, size=(32, 16))
    app = py_aep.new("25.0x50")
    comp = app.project.root_folder.add_comp("Main", 1920, 1080, 1.0, 5.0, 25.0)
    comp.add(app.project.import_file(ImportOptions(str(psd))))
    out = root / "Project" / "Proyek PSD.aep"
    out.parent.mkdir(parents=True, exist_ok=True)
    app.project.save(str(out))
    return out, psd


def test_downgrade_copies_psd_for_2019(tmp_path):
    """PSD dengan info compositor tidak terbaca AE 2019: disalin tanpa blok itu dan project memakai salinannya."""
    from collect_files_plus import psdfix

    src, psd = _psd_project(tmp_path)
    before = psd.read_bytes()
    res = dg.downgrade(src)
    folder = tmp_path / "Project" / "Proyek PSD_AE2019 PSD"
    assert res.ok, res.mismatches
    assert res.psd_copies == [(str(psd), folder / "Frame 3.psd")] and not res.psd_missing
    assert psd.read_bytes() == before                                   # PSD asli tidak diubah
    assert psdfix.unreadable_blocks(folder / "Frame 3.psd") == []
    assert dg.psd_footage(dg._load(res.dst.read_bytes())[0]) == [str(folder / "Frame 3.psd")]
    alas = [c for c in _tree(res.dst) if c.cid == b"alas"][0]
    assert b'"ascendcount_base":1,"ascendcount_target":2' in alas.body  # path relatif dari project
    assert any("Proyek PSD_AE2019 PSD" in line for line in dg.summary_lines(res))

    res21 = dg.downgrade(src, year=2021)                                # AE 2021 membaca PSD ini
    assert not res21.psd_copies and not (tmp_path / "Project" / "Proyek PSD_AE2021 PSD").exists()
    assert dg.psd_footage(dg._load(res21.dst.read_bytes())[0]) == [str(psd)]

    psd.unlink()                                                        # PSD hilang: tidak bisa disalin
    res2 = dg.downgrade(src, tmp_path / "lagi.aep")
    assert res2.ok and not res2.psd_copies and res2.psd_missing == [str(psd)]
    assert any("Frame 3.psd" in line for line in dg.summary_lines(res2))
