"""Validate resumable render identity without importing Blender."""
import hashlib
import json
from pathlib import Path


def prepare_cache(scene_path, output_prefix, settings, overwrite=False):
    scene = Path(scene_path)
    digest = hashlib.sha256()
    with scene.open('rb') as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b''): digest.update(chunk)
    identity = {'scene_sha256': digest.hexdigest(), 'settings': settings}
    prefix = Path(output_prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    manifest = prefix.parent / (prefix.name + 'render.json')
    frames = [p for p in prefix.parent.glob(prefix.name + '*.png')
              if p.stem[len(prefix.name):].isdigit()]
    previous = json.loads(manifest.read_text(encoding='utf-8')) if manifest.exists() else None
    if frames and previous != identity and not overwrite:
        raise ValueError('render identity changed or missing; choose a new frame directory or --overwrite')
    if overwrite:
        for frame in frames: frame.unlink()
    else:
        # Interrupted renders may leave empty placeholders; these are not completed frames.
        for frame in frames:
            if frame.stat().st_size == 0: frame.unlink()
    manifest.write_text(json.dumps(identity, indent=2), encoding='utf-8')
