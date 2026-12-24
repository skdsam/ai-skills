#!/usr/bin/env python3
"""Automated in-Blender animated WebP capture & encoding pipeline for Superhive.

Captures real add-on workflows directly from Blender (3D Viewport + N-Panel / Outliner)
and encodes them into compact, looping 1200x700 animated .webp clips (~120-300 KB).

Subcommands:
  capture        Launch Blender, execute a demo_shots.json storyboard via a modal
                 UI timer, screenshot each step/frame, and encode animated .webp files.
  encode         Convert a video (.mp4/.mkv/.mov/.gif) or PNG frame folder to an
                 optimized 1200x700 looping animated .webp.
  init-manifest  Write a starter demo_shots.json storyboard file.

Examples:
  python capture_blender_demos.py init-manifest --output superhive/demo_shots.json
  python capture_blender_demos.py capture \\
      --manifest superhive/demo_shots.json \\
      --output-dir superhive \\
      --blender "C:/Program Files/Blender Foundation/Blender 4.4/blender.exe"
  python capture_blender_demos.py encode \\
      --input capture.mp4 \\
      --output superhive/feature-demo.webp \\
      --fps 12 --quality 75
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import List, Optional

BLENDER_RUNNER_SCRIPT = r'''
import json
import os
import sys
import time
import bpy

MANIFEST_PATH = os.environ["SUPERHIVE_CAPTURE_MANIFEST"]
FRAMES_ROOT = os.environ["SUPERHIVE_FRAMES_ROOT"]
ADDON_MODULE = os.environ.get("SUPERHIVE_ADDON_MODULE", "").strip()
ADDON_ZIP = os.environ.get("SUPERHIVE_ADDON_ZIP", "").strip()


def log(msg):
    print(f"[superhive-capture] {msg}", flush=True)


def install_or_enable_addon():
    if ADDON_ZIP and os.path.isfile(ADDON_ZIP):
        try:
            bpy.ops.preferences.addon_install(filepath=ADDON_ZIP, overwrite=True)
            log(f"Installed add-on ZIP: {ADDON_ZIP}")
        except Exception as exc:
            log(f"Warning: addon_install failed ({exc}); trying existing installation.")
    if ADDON_MODULE:
        for mod_name in (ADDON_MODULE, f"bl_ext.user_default.{ADDON_MODULE}"):
            try:
                bpy.ops.preferences.addon_enable(module=mod_name)
                log(f"Enabled add-on module: {mod_name}")
                return
            except Exception:
                continue
        log(f"Warning: Could not enable module '{ADDON_MODULE}' automatically.")


def configure_ui(ui_cfg):
    scale = ui_cfg.get("ui_scale")
    if scale:
        try:
            bpy.context.preferences.view.ui_scale = float(scale)
        except Exception:
            pass

    show_sidebar = ui_cfg.get("show_sidebar", True)
    sidebar_tab = ui_cfg.get("sidebar_tab", "")
    shading_type = ui_cfg.get("shading_type", "")

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.show_region_ui = bool(show_sidebar)
            if shading_type:
                try:
                    space.shading.type = shading_type
                except Exception:
                    pass
            if sidebar_tab:
                for region in area.regions:
                    if region.type == "UI":
                        try:
                            region.active_panel_category = sidebar_tab
                        except Exception:
                            pass


def build_frame_plan(manifest):
    plan = []
    for shot in manifest.get("shots", []):
        slug = shot["slug"]
        shot_dir = os.path.join(FRAMES_ROOT, slug)
        os.makedirs(shot_dir, exist_ok=True)
        frame_idx = 0

        setup_code = shot.get("setup_code", "")
        if setup_code:
            plan.append({
                "kind": "exec",
                "slug": slug,
                "code": setup_code,
                "label": "setup",
            })

        # Discrete step list (Before -> Action -> After -> Restore)
        for step in shot.get("steps", []):
            code = step.get("code", "")
            frames = max(1, int(step.get("frames", 8)))
            label = step.get("label", "step")
            if code:
                plan.append({"kind": "exec", "slug": slug, "code": code, "label": label})
            for _ in range(frames):
                frame_idx += 1
                plan.append({
                    "kind": "frame",
                    "slug": slug,
                    "filepath": os.path.join(shot_dir, f"frame_{frame_idx:04d}.png"),
                    "per_frame_code": "",
                    "frame_num": frame_idx,
                    "t": 0.0,
                })

        # Optional continuous parameter sweep (e.g., slider / lighting / orbit)
        sweep = shot.get("sweep")
        if sweep:
            total = max(2, int(sweep.get("frames", 36)))
            pf_code = sweep.get("per_frame_code", "")
            for i in range(total):
                t = i / float(total - 1)
                frame_idx += 1
                plan.append({
                    "kind": "frame",
                    "slug": slug,
                    "filepath": os.path.join(shot_dir, f"frame_{frame_idx:04d}.png"),
                    "per_frame_code": pf_code,
                    "frame_num": frame_idx,
                    "t": t,
                })

        teardown_code = shot.get("teardown_code", "")
        if teardown_code:
            plan.append({"kind": "exec", "slug": slug, "code": teardown_code, "label": "teardown"})

    return plan


class WM_OT_superhive_capture_runner(bpy.types.Operator):
    bl_idname = "wm.superhive_capture_runner"
    bl_label = "Superhive Capture Runner"

    _timer = None
    _plan = None
    _index = 0
    _warmup_ticks = 4
    _exec_ns = None

    def execute(self, context):
        with open(MANIFEST_PATH, "r", encoding="utf-8") as fh:
            manifest = json.load(fh)

        install_or_enable_addon()

        global_setup = manifest.get("global_setup_code", "")
        self._exec_ns = {"bpy": bpy, "context": context}
        if global_setup:
            exec(global_setup, self._exec_ns)

        configure_ui(manifest.get("ui", {}))
        self._plan = build_frame_plan(manifest)
        self._index = 0
        self._warmup_ticks = int(manifest.get("warmup_ticks", 5))
        tick_sec = float(manifest.get("tick_seconds", 0.12))

        log(f"Starting capture plan with {len(self._plan)} action(s)...")
        wm = context.window_manager
        self._timer = wm.event_timer_add(tick_sec, window=context.window)
        wm.modal_handler_add(self)
        return {"RUNNING_MODAL"}

    def modal(self, context, event):
        if event.type != "TIMER":
            return {"PASS_THROUGH"}

        if self._warmup_ticks > 0:
            self._warmup_ticks -= 1
            for area in context.screen.areas:
                area.tag_redraw()
            return {"RUNNING_MODAL"}

        if self._index >= len(self._plan):
            log("Capture complete. Quitting Blender.")
            context.window_manager.event_timer_remove(self._timer)
            bpy.ops.wm.quit_blender()
            return {"FINISHED"}

        item = self._plan[self._index]
        self._index += 1

        try:
            if item["kind"] == "exec":
                log(f"[{item['slug']}] exec: {item['label']}")
                self._exec_ns["context"] = context
                exec(item["code"], self._exec_ns)
                bpy.context.view_layer.update()
                for area in context.screen.areas:
                    area.tag_redraw()
            elif item["kind"] == "frame":
                if item["per_frame_code"]:
                    self._exec_ns["context"] = context
                    self._exec_ns["frame_num"] = item["frame_num"]
                    self._exec_ns["t"] = item["t"]
                    exec(item["per_frame_code"], self._exec_ns)
                    bpy.context.view_layer.update()
                    for area in context.screen.areas:
                        area.tag_redraw()
                bpy.ops.screen.screenshot(filepath=item["filepath"])
        except Exception as exc:
            log(f"ERROR on item {self._index} ({item}): {exc}")
            context.window_manager.event_timer_remove(self._timer)
            bpy.ops.wm.quit_blender()
            return {"CANCELLED"}

        return {"RUNNING_MODAL"}


bpy.utils.register_class(WM_OT_superhive_capture_runner)


def _kickoff():
    try:
        bpy.ops.wm.superhive_capture_runner()
    except Exception as exc:
        log(f"Kickoff failed: {exc}")
        bpy.ops.wm.quit_blender()
    return None


bpy.app.timers.register(_kickoff, first_interval=0.8)
'''


def find_blender_executable(explicit: Optional[str]) -> Path:
    if explicit:
        p = Path(explicit)
        if p.is_file():
            return p
        raise FileNotFoundError(f"Blender executable not found: {explicit}")

    in_path = shutil.which("blender")
    if in_path:
        return Path(in_path)

    # Common Windows install paths (prefer newest installed)
    candidates: List[Path] = []
    for base in (Path(r"C:\Program Files\Blender Foundation"), Path(r"C:\Program Files (x86)\Blender Foundation")):
        if base.is_dir():
            for exe in base.glob("Blender */blender.exe"):
                candidates.append(exe)
    if candidates:
        candidates.sort(key=lambda p: p.parent.name, reverse=True)
        return candidates[0]

    raise FileNotFoundError(
        "Blender executable not found. Pass --blender \"C:/Program Files/Blender Foundation/Blender 4.4/blender.exe\"."
    )


def encode_frames_to_webp(
    frame_dir: Path,
    output_webp: Path,
    width: int,
    height: int,
    fps: int,
    quality: int,
) -> None:
    output_webp.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = shutil.which("ffmpeg")
    pattern = str(frame_dir / "frame_%04d.png")

    if ffmpeg:
        vf = (
            f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=#1d1d1d"
        )
        for codec in ("libwebp_anim", "libwebp"):
            cmd = [
                ffmpeg, "-y",
                "-framerate", str(fps),
                "-i", pattern,
                "-vf", vf,
                "-c:v", codec,
                "-lossless", "0",
                "-compression_level", "6",
                "-q:v", str(quality),
                "-loop", "0",
                "-preset", "default",
                "-an",
                "-vsync", "0",
                str(output_webp),
            ]
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode == 0 and output_webp.is_file():
                return
        print(f"Warning: ffmpeg failed ({res.stderr.strip()[:200]}), falling back to Pillow...", file=sys.stderr)

    # Pillow fallback
    from PIL import Image, ImageOps

    pngs = sorted(frame_dir.glob("frame_*.png"))
    if not pngs:
        raise RuntimeError(f"No frames found in {frame_dir}")
    duration_ms = max(20, int(round(1000 / max(1, fps))))
    frames = []
    for p in pngs:
        with Image.open(p) as im:
            rgb = im.convert("RGB")
            fitted = ImageOps.pad(rgb, (width, height), color=(29, 29, 29))
            frames.append(fitted)
    frames[0].save(
        output_webp,
        save_all=True,
        append_images=frames[1:],
        duration=duration_ms,
        loop=0,
        quality=quality,
        method=6,
    )


def encode_media_to_webp(
    src: Path,
    output_webp: Path,
    width: int,
    height: int,
    fps: int,
    quality: int,
) -> None:
    if src.is_dir():
        encode_frames_to_webp(src, output_webp, width, height, fps, quality)
        return

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required to encode video/GIF files to animated WebP.")

    output_webp.parent.mkdir(parents=True, exist_ok=True)
    vf = (
        f"fps={fps},scale={width}:{height}:force_original_aspect_ratio=decrease,"
        f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=#1d1d1d"
    )
    last_err = ""
    for codec in ("libwebp_anim", "libwebp"):
        cmd = [
            ffmpeg, "-y",
            "-i", str(src),
            "-vf", vf,
            "-c:v", codec,
            "-lossless", "0",
            "-compression_level", "6",
            "-q:v", str(quality),
            "-loop", "0",
            "-preset", "default",
            "-an",
            "-vsync", "0",
            str(output_webp),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0 and output_webp.is_file():
            return
        last_err = res.stderr
    raise RuntimeError(f"ffmpeg failed:\n{last_err}")


def cmd_capture(args: argparse.Namespace) -> int:
    manifest_path = Path(args.manifest).resolve()
    if not manifest_path.is_file():
        print(f"ERROR: Manifest not found: {manifest_path}", file=sys.stderr)
        return 2

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    blender_exe = find_blender_executable(args.blender or manifest.get("blender_exe"))
    out_dir = Path(args.output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    width = int(args.width or manifest.get("width", 1200))
    height = int(args.height or manifest.get("height", 700))
    fps = int(args.fps or manifest.get("fps", 12))
    quality = int(args.quality or manifest.get("quality", 75))

    blend_file = args.blend or manifest.get("blend_file")
    addon_module = args.addon_module or manifest.get("addon_module", "")
    addon_zip = args.addon_zip or manifest.get("addon_zip", "")

    with tempfile.TemporaryDirectory(prefix="superhive_cap_") as td:
        td_path = Path(td)
        runner_py = td_path / "runner.py"
        runner_py.write_text(BLENDER_RUNNER_SCRIPT, encoding="utf-8")
        frames_root = td_path / "frames"
        frames_root.mkdir()

        env = os.environ.copy()
        env["SUPERHIVE_CAPTURE_MANIFEST"] = str(manifest_path)
        env["SUPERHIVE_FRAMES_ROOT"] = str(frames_root)
        env["SUPERHIVE_ADDON_MODULE"] = str(addon_module)
        env["SUPERHIVE_ADDON_ZIP"] = str(addon_zip)

        cmd = [str(blender_exe)]
        if blend_file:
            cmd.append(str(Path(blend_file).resolve()))
        cmd += [
            "--window-geometry", "60", "60", str(width), str(height),
            "--python", str(runner_py),
        ]

        print(f"Launching Blender: {blender_exe}")
        print(f"Storyboard: {manifest_path.name} ({len(manifest.get('shots', []))} shot(s)) -> {out_dir}")
        proc = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=args.timeout)
        if proc.stdout:
            for line in proc.stdout.splitlines():
                if "[superhive-capture]" in line:
                    print(f"  {line}")
        if proc.returncode != 0:
            print(f"ERROR: Blender exited with code {proc.returncode}", file=sys.stderr)
            if proc.stderr:
                print(proc.stderr[-1000:], file=sys.stderr)
            return 1

        print(f"\n{'Output WebP':<32} {'Frames':>7} {'KB':>8}  Status")
        print("-" * 62)
        failures = 0
        for shot in manifest.get("shots", []):
            slug = shot["slug"]
            shot_frames = frames_root / slug
            pngs = sorted(shot_frames.glob("frame_*.png"))
            if not pngs:
                print(f"{slug + '.webp':<32} {0:>7} {0:>8.1f}  FAIL (no frames captured)")
                failures += 1
                continue
            out_webp = out_dir / f"{slug}.webp"
            encode_frames_to_webp(
                shot_frames,
                out_webp,
                width=width,
                height=height,
                fps=int(shot.get("fps", fps)),
                quality=int(shot.get("quality", quality)),
            )
            kb = out_webp.stat().st_size / 1024.0
            status = "PASS" if kb <= 500 else "PASS (heavy >500KB: lower fps/quality)"
            print(f"{out_webp.name:<32} {len(pngs):>7} {kb:>8.1f}  {status}")

        print("-" * 62)
        return 1 if failures else 0


def cmd_encode(args: argparse.Namespace) -> int:
    src = Path(args.input)
    out = Path(args.output)
    if not src.exists():
        print(f"ERROR: Input not found: {src}", file=sys.stderr)
        return 2
    encode_media_to_webp(src, out, width=args.width, height=args.height, fps=args.fps, quality=args.quality)
    kb = out.stat().st_size / 1024.0
    print(f"Encoded: {src} -> {out} ({args.width}x{args.height}, {kb:.1f} KB)")
    return 0


def cmd_init_manifest(args: argparse.Namespace) -> int:
    starter = {
        "width": 1200,
        "height": 700,
        "fps": 12,
        "quality": 75,
        "tick_seconds": 0.12,
        "warmup_ticks": 6,
        "addon_module": "my_addon_module",
        "addon_zip": "",
        "blend_file": "",
        "ui": {
            "ui_scale": 1.15,
            "show_sidebar": True,
            "sidebar_tab": "MyAddon",
            "shading_type": "SOLID",
        },
        "global_setup_code": "",
        "shots": [
            {
                "slug": "hero-toggle-demo",
                "setup_code": "bpy.ops.object.select_all(action='SELECT')",
                "steps": [
                    {"label": "hold-before", "code": "", "frames": 10},
                    {"label": "run-feature", "code": "# bpy.ops.my_addon.primary_action()", "frames": 18},
                    {"label": "restore-state", "code": "# bpy.ops.my_addon.restore()", "frames": 12},
                ],
            },
            {
                "slug": "parameter-sweep-demo",
                "setup_code": "",
                "sweep": {
                    "frames": 30,
                    "per_frame_code": "bpy.context.active_object.rotation_euler.z = t * 1.5708",
                },
            },
        ],
    }
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(starter, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote starter capture manifest: {out}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Capture real Blender add-on demos to animated WebP.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_cap = sub.add_parser("capture", help="Drive Blender via demo_shots.json and output animated .webp demos.")
    p_cap.add_argument("--manifest", required=True, help="Path to demo_shots.json.")
    p_cap.add_argument("--output-dir", required=True, help="Output folder for .webp clips (e.g., superhive/).")
    p_cap.add_argument("--blender", help="Explicit path to blender.exe (auto-detected if omitted).")
    p_cap.add_argument("--blend", help="Optional .blend scene file override.")
    p_cap.add_argument("--addon-module", help="Optional add-on module name to enable.")
    p_cap.add_argument("--addon-zip", help="Optional add-on .zip to install before capture.")
    p_cap.add_argument("--width", type=int, help="Output width (default: 1200).")
    p_cap.add_argument("--height", type=int, help="Output height (default: 700).")
    p_cap.add_argument("--fps", type=int, help="WebP playback FPS (default: 12).")
    p_cap.add_argument("--quality", type=int, help="WebP quality 0-100 (default: 75).")
    p_cap.add_argument("--timeout", type=int, default=300, help="Blender timeout in seconds (default: 300).")
    p_cap.set_defaults(func=cmd_capture)

    p_enc = sub.add_parser("encode", help="Encode a video, GIF, or PNG frame folder to animated .webp.")
    p_enc.add_argument("--input", required=True, help="Input video/GIF file or directory of frame_*.png.")
    p_enc.add_argument("--output", required=True, help="Output .webp filepath.")
    p_enc.add_argument("--width", type=int, default=1200)
    p_enc.add_argument("--height", type=int, default=700)
    p_enc.add_argument("--fps", type=int, default=12)
    p_enc.add_argument("--quality", type=int, default=75)
    p_enc.set_defaults(func=cmd_encode)

    p_init = sub.add_parser("init-manifest", help="Create a starter demo_shots.json storyboard.")
    p_init.add_argument("--output", required=True, help="Output JSON path.")
    p_init.set_defaults(func=cmd_init_manifest)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
