#!/usr/bin/env python3
"""Verify that the built exports actually load.

Structural pass (always): every `out/*/*.glb` is parsed the way a loader parses
it - container framing, buffer lengths, accessor strides, index ranges, mesh,
material and node links - so a corrupt export is caught without an engine.

Engine passes (optional, each builds a throwaway project under `build/`):

- `--unity [EDITOR]` copies the `.fbx` exports into a minimal Unity project and
  imports them headless, counting the meshes and materials Unity ends up with.
- `--godot [BINARY]` copies the `.glb` exports into a minimal Godot 4 project,
  runs the editor's import pass headless, then loads every model as a scene and
  counts its meshes and materials.

Both write a report of the form `OK <model> meshes=N materials=M [...]` or
`FAIL <model> <reason>` and exit non-zero if any model failed.

    uv run python scripts/check_imports.py
    uv run python scripts/check_imports.py --unity auto
    uv run python scripts/check_imports.py --godot auto
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from voxelkit.config import HD_OUT_DIR, OUT_DIR  # noqa: E402
from voxelkit.glb import read_glb, summarise, validate_glb  # noqa: E402

UNITY_HUB = Path("C:/Program Files/Unity/Hub/Editor")
UNITY_PROJECT = ROOT / "build" / "unity_import_check"
GODOT_PROJECT = ROOT / "build" / "godot_import_check"

IMPORT_SCRIPT = r"""
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

public static class ImportCheck
{
    public static void Run()
    {
        var models = Path.Combine(Application.dataPath, "Models");
        var files = Directory.GetFiles(models, "*.fbx").OrderBy(f => f).ToArray();
        var lines = new List<string>();
        var failed = 0;

        foreach (var file in files)
        {
            var name = Path.GetFileName(file);
            var assetPath = "Assets/Models/" + name;
            AssetDatabase.ImportAsset(assetPath, ImportAssetOptions.ForceSynchronousImport);

            var model = AssetDatabase.LoadAssetAtPath<GameObject>(assetPath);
            if (model == null)
            {
                lines.Add("FAIL " + name + ": importer produced no GameObject");
                failed++;
                continue;
            }

            var staticMeshes = model.GetComponentsInChildren<MeshFilter>()
                .Count(f => f.sharedMesh != null);
            var skinnedRenderers = model.GetComponentsInChildren<SkinnedMeshRenderer>()
                .Where(r => r.sharedMesh != null)
                .ToArray();
            var meshes = staticMeshes + skinnedRenderers.Length;
            var bones = skinnedRenderers
                .SelectMany(r => r.bones)
                .Where(b => b != null)
                .Distinct()
                .Count();
            var materials = model.GetComponentsInChildren<Renderer>()
                .SelectMany(r => r.sharedMaterials)
                .Where(m => m != null)
                .Select(m => m.name)
                .Distinct()
                .OrderBy(n => n)
                .ToArray();
            if (meshes == 0)
            {
                lines.Add("FAIL " + name + ": imported with no meshes");
                failed++;
                continue;
            }

            var skinInfo = skinnedRenderers.Length > 0
                ? string.Format(" skinned={0} bones={1}", skinnedRenderers.Length, bones)
                : "";
            lines.Add(string.Format("OK {0} meshes={1} materials={2}{3} [{4}]",
                name, meshes, materials.Length, skinInfo, string.Join(",", materials)));
        }

        var report = Path.GetFullPath(Path.Combine(Application.dataPath, "..", "import_report.txt"));
        File.WriteAllLines(report, lines);
        Debug.Log(string.Format("IMPORT CHECK: {0}/{1} models imported",
            files.Length - failed, files.Length));
        EditorApplication.Exit(failed == 0 ? 0 : 1);
    }
}
"""

GODOT_PROJECT_FILE = """config_version=5

[application]

config/name="ImportCheck"
config/features=PackedStringArray("4.4")
"""

# Loads every imported model as a scene; a GLB the importer mangled fails here.
GODOT_CHECK_SCRIPT = """
extends SceneTree

const REPORT_PATH := "res://import_report.txt"


func _init() -> void:
	var models := DirAccess.open("res://models")
	if models == null:
		var missing := FileAccess.open(REPORT_PATH, FileAccess.WRITE)
		missing.store_line("FAIL models: directory missing")
		missing.close()
		quit(2)
		return

	var names: Array[String] = []
	models.list_dir_begin()
	var entry := models.get_next()
	while entry != "":
		if entry.ends_with(".glb"):
			names.append(entry)
		entry = models.get_next()
	models.list_dir_end()
	names.sort()

	if names.is_empty():
		var empty := FileAccess.open(REPORT_PATH, FileAccess.WRITE)
		empty.store_line("FAIL models: no .glb files found to import")
		empty.close()
		quit(2)
		return

	var lines: Array[String] = []
	var failed := 0

	for name in names:
		var packed := load("res://models/" + name) as PackedScene
		if packed == null:
			lines.append("FAIL %s: could not load as a PackedScene" % name)
			failed += 1
			continue

		var node := packed.instantiate()
		var meshes := 0
		var materials := {}
		for candidate in node.find_children("*", "MeshInstance3D", true, false):
			var mesh: Mesh = candidate.mesh
			if mesh == null:
				continue
			meshes += 1
			for surface in range(mesh.get_surface_count()):
				var material := mesh.surface_get_material(surface)
				if material != null and material.resource_name != "":
					materials[material.resource_name] = true
		var skeletons := node.find_children("*", "Skeleton3D", true, false)
		var bones := 0
		for skel in skeletons:
			bones += skel.get_bone_count()
		var anim_names: Array[String] = []
		for player in node.find_children("*", "AnimationPlayer", true, false):
			for anim_name in player.get_animation_list():
				if anim_name != "RESET" and not anim_names.has(anim_name):
					anim_names.append(anim_name)
		anim_names.sort()
		node.free()

		if meshes == 0:
			lines.append("FAIL %s: imported with no meshes" % name)
			failed += 1
			continue

		var keys := materials.keys()
		keys.sort()
		var skel_info := ""
		if skeletons.size() > 0:
			skel_info = " skeletons=%d bones=%d" % [skeletons.size(), bones]
		var anim_info := ""
		if anim_names.size() > 0:
			anim_info = " anims=%d(%s)" % [anim_names.size(), ",".join(anim_names)]
		lines.append("OK %s meshes=%d materials=%d%s%s [%s]"
			% [name, meshes, materials.size(), skel_info, anim_info, ",".join(keys)])

	var report := FileAccess.open(REPORT_PATH, FileAccess.WRITE)
	for line in lines:
		report.store_line(line)
	report.close()
	print("IMPORT CHECK: %d/%d models imported" % [names.size() - failed, names.size()])
	quit(0 if failed == 0 else 1)
"""


def structural_pass(paths: list[Path]) -> int:
    """Validate every GLB; returns how many files failed."""
    failures = 0
    totals = {"vertices": 0, "triangles": 0, "materials": 0}
    for path in paths:
        problems = validate_glb(path)
        if problems:
            failures += 1
            print(f"FAIL {path.relative_to(OUT_DIR)}")
            for problem in problems:
                print(f"     {problem}")
            continue
        counts = summarise(read_glb(path))
        for key in totals:
            totals[key] += counts[key]

    print(
        f"glTF structure: {len(paths) - failures}/{len(paths)} files valid, "
        f"{totals['vertices']:,} vertices, {totals['triangles']:,} triangles, "
        f"{totals['materials']:,} material slots"
    )
    return failures


def find_unity(requested: str | None) -> Path | None:
    if requested and requested != "auto":
        return Path(requested)
    editors = sorted(UNITY_HUB.glob("*/Editor/Unity.exe"))
    return editors[-1] if editors else None


def find_godot(requested: str | None) -> Path | None:
    if requested and requested != "auto":
        return Path(requested)
    for root in (Path.home() / "Downloads", Path("C:/Program Files")):
        if root.is_dir():
            matches = sorted(root.glob("Godot*/Godot*.exe"))
            if matches:
                return matches[-1]
    return None


def _read_report(report: Path) -> tuple[int, list[str]]:
    """Print a report's failures; returns (models checked, failure lines)."""
    if not report.exists():
        return 0, []
    lines = [line for line in report.read_text(encoding="utf-8").splitlines() if line]
    failures = [line for line in lines if line.startswith("FAIL")]
    for line in failures:
        print(f"     {line}")
    return len(lines), failures


def _finish(project: Path, keep: bool, label: str) -> None:
    if keep:
        print(f"{label}: project kept at {project}")
    else:
        shutil.rmtree(project, ignore_errors=True)


def unity_pass(editor: Path, export_dir: Path, keep: bool, timeout_s: int) -> int:
    if UNITY_PROJECT.exists():
        shutil.rmtree(UNITY_PROJECT)
    models = UNITY_PROJECT / "Assets" / "Models"
    editor_dir = UNITY_PROJECT / "Assets" / "Editor"
    settings = UNITY_PROJECT / "ProjectSettings"
    for directory in (models, editor_dir, settings):
        directory.mkdir(parents=True, exist_ok=True)

    (settings / "ProjectVersion.txt").write_text(
        f"m_EditorVersion: {editor.parent.parent.name}\n", encoding="utf-8"
    )
    (editor_dir / "ImportCheck.cs").write_text(IMPORT_SCRIPT, encoding="utf-8")
    exports = sorted(export_dir.glob("*/*.fbx"))
    for path in exports:
        shutil.copy2(path, models / path.name)

    log = UNITY_PROJECT / "unity.log"
    print(f"unity: importing {len(exports)} FBX files headless with {editor.parent.parent.name}")
    try:
        subprocess.run(
            [
                str(editor), "-batchmode", "-nographics", "-quit",
                "-projectPath", str(UNITY_PROJECT),
                "-executeMethod", "ImportCheck.Run",
                "-logFile", str(log),
            ],
            timeout=timeout_s,
            check=False,
        )
    except subprocess.TimeoutExpired:
        print(f"unity: timed out after {timeout_s}s; log at {log}")
        return 1

    checked, failures = _read_report(UNITY_PROJECT / "import_report.txt")
    if checked == 0:
        print(f"unity: no report written; see {log}")
        exit_code = 1
    else:
        print(f"unity: {checked - len(failures)}/{checked} models imported")
        exit_code = 0 if not failures else 1
    _finish(UNITY_PROJECT, keep or exit_code != 0, "unity")
    return exit_code


def godot_pass(binary: Path, export_dir: Path, keep: bool, timeout_s: int) -> int:
    if GODOT_PROJECT.exists():
        shutil.rmtree(GODOT_PROJECT)
    models = GODOT_PROJECT / "models"
    models.mkdir(parents=True)
    (GODOT_PROJECT / "project.godot").write_text(GODOT_PROJECT_FILE, encoding="utf-8")
    (GODOT_PROJECT / "check_scene.gd").write_text(GODOT_CHECK_SCRIPT, encoding="utf-8")

    exports = sorted(export_dir.glob("*/*.glb"))
    for path in exports:
        shutil.copy2(path, models / path.name)

    log = GODOT_PROJECT / "godot.log"
    print(f"godot: importing {len(exports)} GLB files headless with {binary.name}")
    try:
        import_run = subprocess.run(
            [str(binary), "--headless", "--path", str(GODOT_PROJECT), "--import"],
            capture_output=True, text=True, timeout=timeout_s, check=False,
        )
        log.write_text(import_run.stdout + import_run.stderr, encoding="utf-8")
        if import_run.returncode != 0:
            print(f"godot: import pass exited {import_run.returncode}; see {log}")
            _finish(GODOT_PROJECT, True, "godot")
            return 1

        check_run = subprocess.run(
            [
                str(binary), "--headless", "--path", str(GODOT_PROJECT),
                "--script", "res://check_scene.gd",
            ],
            capture_output=True, text=True, timeout=timeout_s, check=False,
        )
        log.write_text(log.read_text(encoding="utf-8") + check_run.stdout + check_run.stderr,
                       encoding="utf-8")
    except subprocess.TimeoutExpired:
        print(f"godot: timed out after {timeout_s}s; log at {log}")
        return 1

    checked, failures = _read_report(GODOT_PROJECT / "import_report.txt")
    if checked == 0:
        print(f"godot: no report written; see {log}")
        exit_code = 1
    else:
        print(f"godot: {checked - len(failures)}/{checked} models imported")
        exit_code = 0 if not failures else 1
    _finish(GODOT_PROJECT, keep or exit_code != 0, "godot")
    return exit_code


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--unity", nargs="?", const="auto", metavar="EDITOR",
        help="batch-import the FBX exports in Unity; omit the value to auto-detect",
    )
    parser.add_argument(
        "--godot", nargs="?", const="auto", metavar="BINARY",
        help="import the GLB exports with Godot 4; omit the value to auto-detect",
    )
    parser.add_argument(
        "--hd", action="store_true",
        help="check the parallel HD exports under out/hd/ instead of out/",
    )
    parser.add_argument(
        "--theme", metavar="THEME",
        help="check a specific theme subfolder (combines with --hd if set)",
    )
    parser.add_argument(
        "--dir", type=Path, metavar="PATH",
        help="explicit export root directory containing <category>/*.glb files",
    )
    parser.add_argument("--keep", action="store_true", help="keep the temporary projects")
    parser.add_argument("--timeout", type=int, default=1800, help="per-step timeout in seconds")
    args = parser.parse_args(argv)

    if args.dir is not None:
        export_dir = args.dir
    else:
        base = HD_OUT_DIR if args.hd else OUT_DIR
        export_dir = base / args.theme if (args.theme and args.theme != "cyberpunk") else base

    exports = sorted(export_dir.glob("*/*.glb"))
    if not exports:
        builder = "scripts/build_hd.py" if args.hd else "scripts/build_all.py"
        print(f"no GLB exports under {export_dir}; run {builder} first")
        return 2

    failures = structural_pass(exports)
    exit_code = 1 if failures else 0

    if args.unity is not None:
        editor = find_unity(args.unity)
        if editor is None or not editor.exists():
            print(f"unity: no editor at {editor or UNITY_HUB}; pass --unity PATH")
            return 2
        exit_code |= unity_pass(editor, export_dir, args.keep, args.timeout)

    if args.godot is not None:
        godot = find_godot(args.godot)
        if godot is None or not godot.exists():
            print(f"godot: no binary found; pass --godot PATH")
            return 2
        exit_code |= godot_pass(godot, export_dir, args.keep, args.timeout)

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
