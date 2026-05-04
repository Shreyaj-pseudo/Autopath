import os
import json
import re
from datetime import datetime
from collections import Counter
from typing import List, Dict, Any, Iterable

import config


class FolderScanner:
    def scan_structure(self, root_folder: str) -> Dict[str, Any]:
        root_folder = os.path.abspath(root_folder)
        if not os.path.isdir(root_folder):
            return {}

        nodes: Dict[str, Dict[str, Any]] = {}

        for current_path, dirnames, filenames in os.walk(root_folder):
            rel = os.path.relpath(current_path, root_folder)
            depth = 0 if rel == "." else rel.count(os.sep) + 1

            node = {
                "path": current_path,
                "name": os.path.basename(current_path) or current_path,
                "depth": depth,
                "extensions": self._get_extensions(filenames),
                "sample_files": filenames[:5],
                "children": [],
            }
            nodes[current_path] = node

            if current_path != root_folder:
                parent_path = os.path.dirname(current_path)
                parent = nodes.get(parent_path)
                if parent is not None:
                    parent["children"].append(node)

            if depth >= 4:
                dirnames[:] = []

        return nodes.get(root_folder, {})

    def detect_naming_convention(self, folder_path: str) -> str:
        try:
            entries = os.listdir(folder_path)
        except OSError:
            return "mixed"

        files = [f for f in entries if os.path.isfile(os.path.join(folder_path, f))]
        if not files:
            return "mixed"

        counts = Counter()
        for filename in files:
            name, _ = os.path.splitext(filename)
            pattern = self._match_pattern(name)
            if pattern:
                counts[pattern] += 1

        if not counts:
            return "mixed"

        top_count = max(counts.values())
        top = [p for p, c in counts.items() if c == top_count]
        return top[0] if len(top) == 1 else "mixed"

    def build_profile(self, root_folders: List[str]) -> Dict[str, Any]:
        scanned_folders: List[str] = []
        folder_metadata: Dict[str, Dict[str, Any]] = {}
        conventions: List[str] = []

        for root in root_folders:
            structure = self.scan_structure(root)
            for node in self._iter_nodes(structure):
                path = node["path"]
                scanned_folders.append(path)
                naming = self.detect_naming_convention(path)
                folder_metadata[path] = {
                    "extensions": node["extensions"],
                    "naming_convention": naming,
                    "sample_files": node["sample_files"],
                }
                conventions.append(naming)

        profile = {
            "scanned_folders": scanned_folders,
            "folder_metadata": folder_metadata,
            "global_naming_convention": self._most_common(conventions),
            "last_scanned": datetime.now().isoformat(timespec="seconds"),
        }
        return profile

    def save_profile(self, profile: Dict[str, Any]) -> None:
        os.makedirs(os.path.dirname(config.PROFILE_PATH), exist_ok=True)
        with open(config.PROFILE_PATH, "w", encoding="utf-8") as f:
            json.dump(profile, f, indent=2)

    def load_profile(self) -> Dict[str, Any]:
        if not os.path.exists(config.PROFILE_PATH):
            return {}
        try:
            with open(config.PROFILE_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except (OSError, json.JSONDecodeError):
            return {}

    def _get_extensions(self, filenames: List[str]) -> List[str]:
        exts = set()
        for name in filenames:
            _, ext = os.path.splitext(name)
            if ext:
                exts.add(ext)
        return sorted(exts)

    def _match_pattern(self, name: str) -> str | None:
        if re.match(r"^[A-Za-z0-9]+(_[A-Za-z0-9]+)+$", name):
            return "snake_case"
        if re.match(r"^[A-Za-z0-9]+(-[A-Za-z0-9]+)+$", name):
            return "kebab-case"
        if re.match(r"^(?:[A-Z][a-z0-9]+)+$", name):
            return "PascalCase"
        if re.match(r"^[A-Za-z0-9]+( [A-Za-z0-9]+)+$", name):
            return "spaced"
        return None

    def _iter_nodes(self, node: Dict[str, Any]) -> Iterable[Dict[str, Any]]:
        if not node:
            return
        yield node
        for child in node.get("children", []):
            yield from self._iter_nodes(child)

    def _most_common(self, items: List[str]) -> str:
        if not items:
            return "mixed"
        counts = Counter(items)
        top_count = max(counts.values())
        top = [p for p, c in counts.items() if c == top_count]
        return top[0] if len(top) == 1 else "mixed"