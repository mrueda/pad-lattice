"""Verify GStreamer discovery and WAV decoding inside a final AppImage.

Only a temporary extracted copy is altered: replace its desktop executable with
a probe, preserving AppRun and its library/plugin environment. The installer
itself is never modified. This is a media packaging test, not a GUI smoke test.
"""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def check(image: Path) -> None:
    inspect = shutil.which("gst-inspect-1.0")
    launch = shutil.which("gst-launch-1.0")
    if not inspect or not launch:
        raise RuntimeError("Install gstreamer1.0-tools to run the media check")
    image = image.resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="pad-lattice-media-") as temporary:
        root = Path(temporary)
        subprocess.run([str(image), "--appimage-extract"], cwd=root,
                       stdout=subprocess.DEVNULL, check=True, timeout=120)
        app = root / "squashfs-root"
        plugins = list(app.rglob("libgstapp.so"))
        if not plugins or not list(app.rglob("libgstautodetect.so")):
            raise RuntimeError("AppImage is missing appsink/autoaudiosink plugins")
        wave = next(app.rglob("earcon-success-none.wav"), None)
        if wave is None:
            raise RuntimeError("AppImage is missing the bundled test earcon")
        # The real launcher supplies exactly the environment used at double-click.
        target = app / "usr/bin/pad-lattice-desktop"
        if not target.is_file() or target.is_symlink():
            raise RuntimeError("Unexpected desktop executable layout")
        target.unlink()
        target.write_text('''#!/bin/bash
set -eu
for element in appsink autoaudiosink wavparse audioconvert fakesink; do
    "$PL_GST_INSPECT" "$element" > "$PL_PROBE_OUTPUT"
    if ! grep -F "$APPDIR/" "$PL_PROBE_OUTPUT" > /dev/null; then
        echo "Plugin $element was not loaded from the AppImage" >&2
        exit 1
    fi
done
exec "$PL_GST_LAUNCH" -q filesrc "location=$PL_TEST_WAV" ! wavparse ! audioconvert ! fakesink
''', encoding="ascii")
        target.chmod(0o755)
        env = {key: value for key, value in os.environ.items()
               if not key.startswith("GST_") and key not in {"APPDIR", "APPIMAGE", "LD_LIBRARY_PATH"}}
        env.update(PL_GST_INSPECT=inspect, PL_GST_LAUNCH=launch,
                   PL_TEST_WAV=str(wave), PL_PROBE_OUTPUT=str(root / "probe.txt"),
                   GST_REGISTRY=str(root / "registry.bin"))
        subprocess.run([str(app / "AppRun")], cwd=app, env=env, check=True, timeout=60)
        print(f"Packaged media passed: {image.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", nargs="+", type=Path)
    for image in parser.parse_args().images:
        check(image)
