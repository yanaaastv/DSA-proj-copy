import json
import os
import sys
from typing import Dict, Any
from ui import Colors

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BIBLE_FILE = os.path.join(BASE_DIR, "bible.json")
BOOKMARKS_FILE = os.path.join(BASE_DIR, "bookmarks.json")
VOTD_FILE = os.path.join(BASE_DIR, "verse_of_the_day.json")
HISTORY_FILE = os.path.join(BASE_DIR, "history.json")


class DataLoaderMixin:
    def _load_bible(self) -> Dict[str, Any]:
        """Load Bible data with improved error handling."""
        try:
            with open(BIBLE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"{Colors.RED}❌ ERROR: Could not load Bible data: {e}{Colors.ENDC}")
            sys.exit(1)

    def _load_bookmarks(self):
        """Load bookmarks from file."""
        try:
            with open(BOOKMARKS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def _save_bookmarks(self):
        """Save bookmarks to file."""
        try:
            with open(BOOKMARKS_FILE, "w", encoding="utf-8") as f:
                json.dump(self.bookmarks, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"{Colors.RED}❌ ERROR: Could not save bookmarks. {e}{Colors.ENDC}")

    def _load_votd(self):
        try:
            with open(VOTD_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}

    def _save_votd(self, data):
        with open(VOTD_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def _load_history(self) -> list[str]:
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _save_history(self):
        try:
            with open(HISTORY_FILE, "w", encoding="utf-8") as f:
                json.dump(self.search_history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(
                f"{Colors.RED}❌ ERROR: Could not save search history. {e}{Colors.ENDC}"
            )
