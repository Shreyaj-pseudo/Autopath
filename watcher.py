import os
import time
import threading
from datetime import datetime
from typing import Callable

from watchdog.events import FileSystemEventHandler, FileCreatedEvent, FileMovedEvent
from watchdog.observers import Observer
import config


class _FileEventHandler(FileSystemEventHandler):
    _recently_seen = {}

    def __init__(self, on_new_file: Callable[[str], None]) -> None:
        self._on_new_file = on_new_file

    def _is_temporary(self, filename: str) -> bool:
        return (
            filename.startswith("~$")
            or filename.startswith(".")
            or filename.endswith(".tmp")
            or filename.endswith(".crdownload")
            or filename.endswith(".part")
        )

    def _handle_path(self, filepath: str) -> None:
        filename = os.path.basename(filepath)
        if self._is_temporary(filename):
            return

        now = time.time()
        last = self._recently_seen.get(filepath)
        if last is not None and (now - last) < 3:
            return
        self._recently_seen[filepath] = now

        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] DETECTED: {filename}")
        threading.Timer(2.0, lambda: self._on_new_file(filepath)).start()

    def on_created(self, event):
        if isinstance(event, FileCreatedEvent) and not event.is_directory:
            self._handle_path(event.src_path)

    def on_moved(self, event):
        if isinstance(event, FileMovedEvent) and not event.is_directory:
            self._handle_path(event.dest_path)


class FileWatcher:
    def __init__(self, on_new_file: Callable[[str], None]) -> None:
        self._on_new_file = on_new_file
        self._observer = Observer()
        self._handler = _FileEventHandler(self._on_new_file)

    def start(self) -> None:
        self._observer.schedule(
            self._handler, config.WATCH_FOLDER, recursive=False
        )
        self._observer.start()

    def stop(self) -> None:
        self._observer.stop()
        self._observer.join()