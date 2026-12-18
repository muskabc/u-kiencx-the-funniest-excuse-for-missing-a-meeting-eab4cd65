"""Publish the one-line meeting excuse to the scorer's output folder.

The write is done through a short-lived sibling file followed by an
atomic rename, so a reader never observes a half-written entry.  All
permission tweaks are advisory: the scorer may own the output folder,
in which case chmod simply fails and is ignored.
"""

import os
import tempfile
from pathlib import Path

OUTPUT_FOLDER = Path("/output")
ENTRY_FILENAME = "entry.txt"
EXCUSE = "Sorry, I saw the reminder, nodded like we had an understanding, then betrayed us both."


def _chmod_quietly(path, mode):
    """Try to set ``mode`` on ``path``; never let a refusal abort us."""
    try:
        os.chmod(path, mode)
    except OSError:
        return False
    return True


def _ensure_folder(folder):
    """Create ``folder`` when absent, leaving any existing one intact."""
    folder.mkdir(parents=True, exist_ok=True)
    _chmod_quietly(folder, 0o755)
    return folder


def _encoded_entry():
    """Return the exact bytes that belong in the entry file."""
    return (EXCUSE + "\n").encode("utf-8")


def _stage_and_swap(destination, payload):
    """Write ``payload`` beside ``destination``, then rename over it."""
    handle, staged_name = tempfile.mkstemp(
        dir=str(destination.parent), prefix=".entry-", suffix=".tmp"
    )
    staged = Path(staged_name)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        _chmod_quietly(staged, 0o644)
        os.replace(staged, destination)
    except BaseException:
        try:
            staged.unlink()
        except OSError:
            pass
        raise


def _write_in_place(destination, payload):
    """Fallback path: overwrite ``destination`` directly, byte for byte.

    Used when staging a sibling file is refused (for example a folder
    that allows modifying an existing entry but not creating new
    names inside it).  The descriptor is opened with a readable mode
    so a freshly created entry starts out world-readable.
    """
    descriptor = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(payload)
        stream.flush()
        os.fsync(stream.fileno())


def _matches(destination, payload):
    """True when ``destination`` already holds exactly ``payload``."""
    try:
        return destination.read_bytes() == payload
    except OSError:
        return False


def _publish(destination, payload):
    """Get ``payload`` into ``destination`` and confirm it landed.

    Prefer the atomic staged rename; if the environment rejects that,
    fall back to writing in place.  Either way, read the result back
    and make one direct repair attempt if the bytes differ.
    """
    try:
        _stage_and_swap(destination, payload)
    except OSError:
        _write_in_place(destination, payload)
    if not _matches(destination, payload):
        _write_in_place(destination, payload)
    _chmod_quietly(destination, 0o644)


def run():
    destination = _ensure_folder(OUTPUT_FOLDER) / ENTRY_FILENAME
    _publish(destination, _encoded_entry())
    return destination


if __name__ in {"__main__", "__mp_main__"}:
    run()
