import os
import time

import config
from watcher import FileWatcher
from scanner import FolderScanner


def on_new_file(filepath: str) -> None:
    print(f"New file ready for processing: {filepath}")


def ensure_profile() -> None:
    scanner = FolderScanner()
    profile = scanner.load_profile()

    if not profile:
        raw = input(
            "AutoPath needs to learn your folder structure. Enter up to 3 root folders to scan (comma separated), e.g. C:/Users/you/Documents, C:/Users/you/Desktop: "
        )
        roots = [r.strip() for r in raw.split(",") if r.strip()]
        roots = [r for r in roots if os.path.isdir(r)][:3]

        if roots:
            profile = scanner.build_profile(roots)
            scanner.save_profile(profile)
            count = len(profile.get("scanned_folders", []))
            dominant = profile.get("global_naming_convention", "mixed")
            print(
                f"Scanned {count} folders. Detected dominant naming convention: {dominant}"
            )


def main() -> None:
    print("AutoPath starting...")
    ensure_profile()
    watcher = FileWatcher(on_new_file)
    watcher.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        watcher.stop()


if __name__ == "__main__":
    main()