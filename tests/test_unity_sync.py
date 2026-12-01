import hashlib
import json
from pathlib import Path

import pytest

from voxelkit.unity_sync import SyncAction, SyncConflict, apply_sync, plan_sync


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _export(src_dir: Path, name: str, *, act: str = "station", category: str = "props") -> Path:
    """Write a fake exported model: an FBX and its manifest, as build_hd leaves them."""
    src_dir.mkdir(parents=True, exist_ok=True)
    (src_dir / f"{name}.fbx").write_bytes(f"fbx {name}".encode())
    manifest = src_dir / f"{name}.manifest.json"
    data = {"id": name, "act": act, "category": category}
    manifest.write_text(json.dumps(data), encoding="utf-8")
    return manifest


def _ledger_after_apply(manifests: list[Path], dest: Path, ledger_path: Path) -> dict[str, str]:
    apply_sync(plan_sync(manifests, dest, {}), dest, ledger_path)
    return json.loads(ledger_path.read_text(encoding="utf-8"))


def test_new_files_copy(tmp_path: Path) -> None:
    manifest = _export(tmp_path / "src", "crate_clean")
    actions = plan_sync([manifest], tmp_path / "dest", {})
    assert {a.kind for a in actions} == {"copy"}
    assert {a.src.name for a in actions} == {"crate_clean.fbx", "crate_clean.manifest.json"}


def test_unchanged_files_skip(tmp_path: Path) -> None:
    dest = tmp_path / "dest"
    manifest = _export(tmp_path / "src", "crate_clean")
    ledger = _ledger_after_apply([manifest], dest, tmp_path / "ledger.json")
    actions = plan_sync([manifest], dest, ledger)
    assert [a.kind for a in actions] == ["skip", "skip"]


def test_changed_source_copies(tmp_path: Path) -> None:
    dest = tmp_path / "dest"
    manifest = _export(tmp_path / "src", "crate_clean")
    ledger = _ledger_after_apply([manifest], dest, tmp_path / "ledger.json")
    (tmp_path / "src" / "crate_clean.fbx").write_bytes(b"rebuilt fbx")
    kinds = {a.src.name: a.kind for a in plan_sync([manifest], dest, ledger)}
    assert kinds == {"crate_clean.fbx": "copy", "crate_clean.manifest.json": "skip"}


def test_untracked_dest_conflicts(tmp_path: Path) -> None:
    dest = tmp_path / "dest"
    manifest = _export(tmp_path / "src", "crate_clean")
    stray = dest / "station" / "props" / "crate_clean.fbx"
    stray.parent.mkdir(parents=True)
    stray.write_bytes(b"someone else's file")
    with pytest.raises(SyncConflict) as err:
        plan_sync([manifest], dest, {})
    assert err.value.paths == [stray]


def test_hand_edited_dest_conflicts(tmp_path: Path) -> None:
    dest = tmp_path / "dest"
    manifest = _export(tmp_path / "src", "crate_clean")
    ledger = _ledger_after_apply([manifest], dest, tmp_path / "ledger.json")
    edited = dest / "station" / "props" / "crate_clean.manifest.json"
    edited.write_text("{}", encoding="utf-8")
    with pytest.raises(SyncConflict) as err:
        plan_sync([manifest], dest, ledger)
    assert err.value.paths == [edited]


def test_conflict_lists_all_paths(tmp_path: Path) -> None:
    dest = tmp_path / "dest"
    manifests = [_export(tmp_path / "src", n) for n in ("a_clean", "b_clean")]
    strays = [dest / "station" / "props" / f"{n}.fbx" for n in ("a_clean", "b_clean")]
    for stray in strays:
        stray.parent.mkdir(parents=True, exist_ok=True)
        stray.write_bytes(b"stray")
    with pytest.raises(SyncConflict) as err:
        plan_sync(manifests, dest, {})
    assert sorted(err.value.paths) == sorted(strays)
    assert all(str(p) in str(err.value) for p in strays)


def test_apply_writes_ledger(tmp_path: Path) -> None:
    dest = tmp_path / "dest"
    manifest = _export(tmp_path / "src", "crate_clean")
    ledger = _ledger_after_apply([manifest], dest, tmp_path / "ledger.json")
    copied = dest / "station" / "props" / "crate_clean.fbx"
    assert copied.read_bytes() == b"fbx crate_clean"
    assert ledger == {
        "station/props/crate_clean.fbx": _sha(copied),
        "station/props/crate_clean.manifest.json": _sha(
            copied.with_name("crate_clean.manifest.json")
        ),
    }


def test_apply_keeps_ledger_entries_for_files_not_in_this_sync(tmp_path: Path) -> None:
    dest = tmp_path / "dest"
    ledger_path = tmp_path / "ledger.json"
    first = _export(tmp_path / "src", "a_clean")
    second = _export(tmp_path / "src", "b_clean")
    _ledger_after_apply([first], dest, ledger_path)
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    apply_sync(plan_sync([second], dest, ledger), dest, ledger_path)
    assert set(json.loads(ledger_path.read_text(encoding="utf-8"))) == {
        "station/props/a_clean.fbx", "station/props/a_clean.manifest.json",
        "station/props/b_clean.fbx", "station/props/b_clean.manifest.json",
    }


def test_untracked_dest_identical_to_source_skips(tmp_path: Path) -> None:
    dest = tmp_path / "dest"
    manifest = _export(tmp_path / "src", "crate_clean")
    orphan = dest / "station" / "props" / "crate_clean.fbx"
    orphan.parent.mkdir(parents=True)
    orphan.write_bytes(b"fbx crate_clean")
    kinds = {a.src.name: a.kind for a in plan_sync([manifest], dest, {})}
    assert kinds == {"crate_clean.fbx": "skip", "crate_clean.manifest.json": "copy"}


def test_apply_records_ledger_for_files_copied_before_a_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import shutil

    from voxelkit import unity_sync

    dest = tmp_path / "dest"
    ledger_path = tmp_path / "ledger.json"
    manifests = [_export(tmp_path / "src", n) for n in ("a_clean", "b_clean")]
    actions = plan_sync(manifests, dest, {})
    real_copy = shutil.copyfile

    def failing_copy(src: Path, dst: Path) -> None:
        if Path(src).name == "b_clean.fbx":
            raise OSError(22, "Invalid argument", str(dst))
        real_copy(src, dst)

    monkeypatch.setattr(unity_sync.shutil, "copyfile", failing_copy)
    with pytest.raises(OSError):
        apply_sync(actions, dest, ledger_path)
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    assert set(ledger) == {"station/props/a_clean.fbx", "station/props/a_clean.manifest.json"}


def test_dest_layout_uses_act_and_category(tmp_path: Path) -> None:
    dest = tmp_path / "dest"
    manifest = _export(tmp_path / "src", "medkit_clean", act="shared", category="items")
    actions = plan_sync([manifest], dest, {})
    assert {a.dest for a in actions} == {
        dest / "shared" / "items" / "medkit_clean.fbx",
        dest / "shared" / "items" / "medkit_clean.manifest.json",
    }


def test_missing_fbx_fails_loudly(tmp_path: Path) -> None:
    manifest = _export(tmp_path / "src", "crate_clean")
    (tmp_path / "src" / "crate_clean.fbx").unlink()
    with pytest.raises(FileNotFoundError, match="crate_clean.fbx"):
        plan_sync([manifest], tmp_path / "dest", {})


def test_sync_action_is_frozen(tmp_path: Path) -> None:
    action = SyncAction("copy", tmp_path / "a", tmp_path / "b")
    with pytest.raises(AttributeError):
        action.kind = "skip"  # type: ignore[misc]


def _run_cli(*args: str) -> "subprocess.CompletedProcess[str]":
    import subprocess
    import sys

    script = Path(__file__).resolve().parents[1] / "scripts" / "sync_to_unity.py"
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True)


def test_cli_dry_run_writes_nothing(tmp_path: Path) -> None:
    _export(tmp_path / "src" / "props", "crate_clean")
    (tmp_path / "src" / "palette.json").write_text("{}", encoding="utf-8")
    dest = tmp_path / "dest"
    result = _run_cli("--src", str(tmp_path / "src"), "--dest", str(dest), "--dry-run")
    assert result.returncode == 0, result.stderr
    assert "copy  station/props/crate_clean.fbx" in result.stdout
    assert "3 to copy, 0 unchanged" in result.stdout
    assert not dest.exists()


def test_cli_conflict_exits_nonzero_and_lists_path(tmp_path: Path) -> None:
    _export(tmp_path / "src" / "props", "crate_clean")
    (tmp_path / "src" / "palette.json").write_text("{}", encoding="utf-8")
    stray = tmp_path / "dest" / "station" / "props" / "crate_clean.fbx"
    stray.parent.mkdir(parents=True)
    stray.write_bytes(b"stray")
    result = _run_cli("--src", str(tmp_path / "src"), "--dest", str(tmp_path / "dest"))
    assert result.returncode == 1
    assert str(stray) in result.stderr
    assert stray.read_bytes() == b"stray"


def test_extra_files_follow_conflict_rules(tmp_path: Path) -> None:
    dest = tmp_path / "dest"
    ledger_path = tmp_path / "ledger.json"
    palette = tmp_path / "src" / "palette.json"
    palette.parent.mkdir(parents=True)
    palette.write_text('{"hull": {}}', encoding="utf-8")
    extra = {palette: "retro_palette.json"}

    actions = plan_sync([], dest, {}, extra=extra)
    assert actions == [SyncAction("copy", palette, dest / "retro_palette.json")]
    apply_sync(actions, dest, ledger_path)
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    assert [a.kind for a in plan_sync([], dest, ledger, extra=extra)] == ["skip"]

    (dest / "retro_palette.json").write_text("{}", encoding="utf-8")
    with pytest.raises(SyncConflict) as err:
        plan_sync([], dest, ledger, extra=extra)
    assert err.value.paths == [dest / "retro_palette.json"]


def test_cli_syncs_palette(tmp_path: Path) -> None:
    _export(tmp_path / "src" / "props", "crate_clean")
    (tmp_path / "src" / "palette.json").write_text('{"hull": {}}', encoding="utf-8")
    dest = tmp_path / "dest"
    result = _run_cli("--src", str(tmp_path / "src"), "--dest", str(dest))
    assert result.returncode == 0, result.stderr
    assert (dest / "retro_palette.json").read_text(encoding="utf-8") == '{"hull": {}}'


def test_cli_fails_without_palette(tmp_path: Path) -> None:
    _export(tmp_path / "src" / "props", "crate_clean")
    result = _run_cli("--src", str(tmp_path / "src"), "--dest", str(tmp_path / "dest"), "--dry-run")
    assert result.returncode != 0
    assert "palette.json" in result.stderr
