import random
import re
import os
import sys
import time
from typing import Dict, List, Optional, Tuple, Any
import textwrap
import shutil
from collections import OrderedDict

from ui import Colors, UIMixin
from data_loader import DataLoaderMixin
from reference_tools import ReferenceToolsMixin
from search_engine import SearchEngineMixin
from bookmarks import BookmarksMixin
from quiz_engine import QuizEngineMixin
from chapter_overview import ChapterOverviewMixin

# from chapter_overview import ViewHistoryMixin


class BibleApp(
    DataLoaderMixin,
    UIMixin,
    ReferenceToolsMixin,
    SearchEngineMixin,
    BookmarksMixin,
    QuizEngineMixin,
    # ViewHistoryMixin,
    ChapterOverviewMixin,
):
    # Standard Bible Book Abbreviations (DSA: Hash Table/Dictionary for O(1) lookups)
    BOOK_ABBREVIATIONS = {
        "gen": "Genesis",
        "exo": "Exodus",
        "lev": "Leviticus",
        "num": "Numbers",
        "deut": "Deuteronomy",
        "jos": "Joshua",
        "jud": "Judges",
        "rut": "Ruth",
        "1sa": "1 Samuel",
        "2sa": "2 Samuel",
        "1ki": "1 Kings",
        "2ki": "2 Kings",
        "1ch": "1 Chronicles",
        "2ch": "2 Chronicles",
        "ezr": "Ezra",
        "neh": "Nehemiah",
        "est": "Esther",
        "job": "Job",
        "psa": "Psalms",
        "pro": "Proverbs",
        "ecc": "Ecclesiastes",
        "sos": "Song of Solomon",
        "isa": "Isaiah",
        "jer": "Jeremiah",
        "lam": "Lamentations",
        "eze": "Ezekiel",
        "dan": "Daniel",
        "hos": "Hosea",
        "joe": "Joel",
        "amo": "Amos",
        "oba": "Obadiah",
        "jon": "Jonah",
        "mic": "Micah",
        "nah": "Nahum",
        "hab": "Habakkuk",
        "zep": "Zephaniah",
        "hag": "Haggai",
        "zec": "Zechariah",
        "mal": "Malachi",
        "mat": "Matthew",
        "mrk": "Mark",
        "luk": "Luke",
        "jn": "John",
        "act": "Acts",
        "rom": "Romans",
        "1co": "1 Corinthians",
        "2co": "2 Corinthians",
        "gal": "Galatians",
        "eph": "Ephesians",
        "php": "Philippians",
        "col": "Colossians",
        "1th": "1 Thessalonians",
        "2th": "2 Thessalonians",
        "1ti": "1 Timothy",
        "2ti": "2 Timothy",
        "tit": "Titus",
        "phm": "Philemon",
        "heb": "Hebrews",
        "jam": "James",
        "1pe": "1 Peter",
        "2pe": "2 Peter",
        "1jn": "1 John",
        "2jn": "2 John",
        "3jn": "3 John",
        "jud": "Jude",
        "rev": "Revelation",
    }

    def __init__(self):
        # DSA: Nested Hash Map/Trie-like structure for Bible data
        self.bible: Dict[str, Any] = self._load_bible()
        # DSA: Hash Table (Dictionary) for O(1) average lookup/insert/delete
        self.bookmarks: Dict[str, str] = self._load_bookmarks()
        # DSA: Dynamic Array (Python List) used as a limited Queue
        self.search_history: List[str] = []
        self.case_sensitive: bool = False
        # DSA: Array (List) for efficient random choice in the quiz
        self._all_valid_refs: Optional[List[str]] = None
        self._clear_screen()

        self.search_history: List[str] = self._load_history()

    # --- Menu Action Methods ---

    def display_reference(self, ref: str, context: bool = False):
        """Handles display of one or more referenced verses."""

        parsed_ref = self._parse_reference(ref)
        if not parsed_ref:
            print(
                f"{Colors.RED}❌ Invalid reference format or book name: {ref}\n{Colors.ENDC}"
            )
            return

        # ... (rest of display_reference logic remains largely the same)
        book, chap, start_v, end_v = parsed_ref

        title = f"📖 Reference: {book} {chap}:{start_v}{f'-{end_v}' if start_v != end_v else ''}"
        if context:
            title = f"🔎 Contextual View: {book} {chap}:{start_v}{f'-{end_v}' if start_v != end_v else ''}"

        self._print_header(title)

        verses_to_add = []
        found_any = False

        display_start = start_v
        display_end = end_v

        if context:
            display_start = max(1, start_v - 2)
            try:
                max_v = len(self.bible[book][str(chap)].keys())
            except KeyError:
                max_v = display_end
            display_end = min(max_v, end_v + 2)

        for v in range(display_start, display_end + 1):
            text = self.get_verse(book, chap, v)
            if text:
                found_any = True

                if context and start_v <= v <= end_v:
                    print(f"{Colors.BOLD}👉 {book} {chap}:{v}{Colors.ENDC} - {text}")
                else:
                    print(f"{book} {chap}:{v} - {text}")

                if start_v <= v <= end_v:
                    verses_to_add.append((book, chap, v, text))

        if not found_any:
            print(
                f"{Colors.RED}❌ Verse not found. Check your reference (Chapter or Verse might be out of range).\n{Colors.ENDC}"
            )
        else:
            print()
            save = (
                input(
                    f"{Colors.BOLD}Add the *core* verses to bookmarks? (y/n): {Colors.ENDC}"
                )
                .lower()
                .strip()
            )
            if save == "y":
                for b, c, v, t in verses_to_add:
                    self._add_bookmark(b, c, v, t)

    # def view_history(self):
    #     self._print_header("SEARCH AND REFERENCE HISTORY")
    #     if not self.search_history:
    #         print("No search or reference history yet.\n")
    #         return

    #     print("Last 15 entries (Newest at the bottom):\n")
    #     for i, q in enumerate(self.search_history[-15:], 1):
    #         print(f"{i}. {q}")
    #     print()

    # ---------- Main Loop ----------

    def main_menu(self):
        """The main interactive loop for the application."""
        while True:
            self._print_header("TERMINAL BIBLE APP - MAIN MENU")

            menu_options = [
                ("[1]", "🔍 Search Keyword, Phrase, and Reference"),
                ("[2]", "📖 Chapter Overview (New! For Browsing)"),
                ("[3]", "🌞 Verse of the Day"),
                ("[4]", "🧠 Flashcard Quiz Mode"),
                ("[5]", "⭐ View Bookmarks"),
                ("[6]", "🗑️ Delete Bookmark"),
                ("[7]", "🕘 Search History"),
                ("[0]", "🚪 Exit"),
            ]

            # UI: Dynamic list generation
            for key, description in menu_options:
                print(f"{Colors.BOLD}{key}.{Colors.ENDC} {description}")

            # UI: Unique Separator Line
            print(f"\n{Colors.HEADER}{'—' * 60}{Colors.ENDC}")
            choice = input(f"{Colors.BOLD}Enter choice: {Colors.ENDC}").strip()

            if choice == "1":
                query = input(
                    f"{Colors.BOLD}Enter keyword or reference (e.g. 'faith' or 'Ps 23'): {Colors.ENDC}"
                ).strip()
                if query:
                    self.search_history.append(query)
                    self._save_history()
                    if self._parse_reference(query):
                        self.display_reference(query, context=False)
                    else:
                        self.search_bible(query)

            elif choice == "2":
                ref = input(
                    f"{Colors.BOLD}Enter Book and Chapter (e.g. Genesis 1): {Colors.ENDC}"
                ).strip()
                m = re.match(r"([1-3]?\s?[A-Za-z.]+)\s+(\d+)", ref, re.IGNORECASE)
                if m:
                    book_name = self._normalize_book_name(m.group(1))
                    try:
                        chapter_num = int(m.group(2))
                        self._display_chapter_overview(book_name, chapter_num)
                    except ValueError:
                        print(f"{Colors.RED}❌ Invalid chapter number.{Colors.ENDC}")
                else:
                    print(
                        f"{Colors.RED}❌ Invalid format. Use 'Book Name Chapter Number'.{Colors.ENDC}"
                    )

            elif choice == "3":
                self.verse_of_the_day()

            elif choice == "4":
                self.flashcard_mode()

            elif choice == "5":
                self.view_bookmarks()

            elif choice == "6":
                self.delete_bookmark()

            elif choice == "7":
                self.view_history()

            elif choice == "0":
                print(
                    f"{Colors.BOLD}👋 Goodbye! Remember, the text is mightier than the sword!{Colors.ENDC}"
                )
                break

            else:
                self._clear_screen()
                self._print_header("TERMINAL BIBLE APP - MAIN MENU")
                print(f"{Colors.RED}⚠️ Invalid option, try again.{Colors.ENDC}")

            if choice != "0":
                input(
                    f"\nPress {Colors.BOLD}Enter{Colors.ENDC} to return to the main menu..."
                )


# ---------- Execution Entry Point ----------
if __name__ == "__main__":
    app = BibleApp()
    app.main_menu()
