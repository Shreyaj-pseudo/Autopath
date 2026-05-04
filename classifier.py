import os
import json
import re
import ast
from typing import Dict, Any

import requests
import ollama
import pdfplumber
from docx import Document

import config

OLLAMA_MODEL = "mistral"
SETTINGS_PATH = "settings.json"


def get_model_name() -> str:
    if os.path.exists(SETTINGS_PATH):
        try:
            with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            model = data.get("ollama_model")
            if isinstance(model, str) and model.strip():
                return model.strip()
        except (OSError, json.JSONDecodeError):
            pass
    return OLLAMA_MODEL


def check_model_available(model_name: str) -> bool:
    try:
        resp = requests.get("http://localhost:11434/api/tags", timeout=2)
        resp.raise_for_status()
    except requests.RequestException:
        print("Ollama is not running. Please start it with: ollama serve")
        return False

    data = resp.json()
    models = [m.get("name") for m in data.get("models", []) if m.get("name")]
    if model_name not in models:
        print(f"Model '{model_name}' not found. Run: ollama pull {model_name}")
        print(f"Available models: {models}")
        return False
    return True


class FileClassifier:
    def extract_text(self, filepath: str) -> str:
        try:
            ext = os.path.splitext(filepath)[1].lower()

            if ext == ".pdf":
                parts = []
                with pdfplumber.open(filepath) as pdf:
                    for page in pdf.pages[:2]:
                        parts.append(page.extract_text() or "")
                return "\n".join(parts).strip()

            if ext == ".docx":
                doc = Document(filepath)
                words = []
                for para in doc.paragraphs:
                    words.extend(para.text.split())
                    if len(words) >= 500:
                        break
                return " ".join(words[:500]).strip()

            if ext in {".txt", ".md", ".py", ".js", ".ts", ".csv"}:
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    return f.read(3000).strip()

            if ext in {".jpg", ".png", ".jpeg", ".gif"}:
                return ""

            return ""
        except Exception:
            return ""

    def classify(self, filepath: str, profile: Dict[str, Any]) -> Dict[str, Any]:
        try:
            requests.get("http://localhost:11434/api/tags", timeout=2).raise_for_status()
        except requests.RequestException:
            raise RuntimeError("Ollama is not running. Please start it with: ollama serve")

        filename = os.path.basename(filepath)
        extension = os.path.splitext(filename)[1].lower()
        extracted_text = self.extract_text(filepath)[: config.Config.MAX_TEXT_CHARS]

        folder_list = "\n".join(profile.get("scanned_folders", []))
        naming = profile.get("global_naming_convention", "mixed")

        system_prompt = (
            "You are a file organization assistant. Your job is to analyze a file and "
            "decide where it belongs in the user's existing folder structure. You must "
            "respond ONLY with valid JSON. No explanation, no markdown, no code fences. "
            "Raw JSON only."
        )

        user_prompt = (
            f"File name: {filename}\n"
            f"File type: {extension}\n"
            f"Content preview: {extracted_text}\n\n"
            f"Existing folders:\n{folder_list}\n\n"
            f"Naming convention in use: {naming}\n\n"
            "Respond with this exact JSON structure:\n"
            "{\n"
            "  'destination_folder': 'full path of best existing folder, or null if none fits',\n"
            "  'new_folder_suggestion': 'full path of a new folder to create if none fits, or null',\n"
            "  'new_filename': 'renamed file following the naming convention',\n"
            "  'confidence': 0.0 to 1.0,\n"
            "  'reason': 'one sentence explanation'\n"
            "}"
        )

        model = get_model_name()
        response = ollama.chat(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        raw = response.get("message", {}).get("content", "")
        return self.parse_response(raw)

    def parse_response(self, raw: str) -> Dict[str, Any]:
        if not raw:
            return {"confidence": 0.0, "reason": "parse failed"}

        text = raw.strip()
        text = re.sub(r"```(?:json)?", "", text, flags=re.IGNORECASE).replace("```", "").strip()

        try:
            data = json.loads(text)
            return data if isinstance(data, dict) else {"confidence": 0.0, "reason": "parse failed"}
        except Exception:
            pass

        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if match:
            block = match.group(0)
            try:
                data = json.loads(block)
                return data if isinstance(data, dict) else {"confidence": 0.0, "reason": "parse failed"}
            except Exception:
                try:
                    data = ast.literal_eval(block)
                    return data if isinstance(data, dict) else {"confidence": 0.0, "reason": "parse failed"}
                except Exception:
                    pass

        return {"confidence": 0.0, "reason": "parse failed"}