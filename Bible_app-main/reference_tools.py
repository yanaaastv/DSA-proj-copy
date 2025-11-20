import re
from typing import Dict, Any, Optional, Tuple, List
from ui import Colors


class ReferenceToolsMixin:
    def _normalize_book_name(self, name: str) -> str:
        """Converts abbreviations to full names using a Hash Table (self.BOOK_ABBREVIATIONS)."""
        name = name.strip().lower().replace(".", "").replace(" ", "")

        if name in self.BOOK_ABBREVIATIONS:
            return self.BOOK_ABBREVIATIONS[name]  # DSA: O(1) average lookup

        for full in self.bible.keys():
            full_clean = full.lower().replace(" ", "")
            if name == full_clean or full_clean.startswith(name):
                return full

        return name.title()

    def _parse_reference(self, ref: str) -> Optional[Tuple[str, int, int, int]]:
        """Parses references using Regular Expressions (advanced string matching)."""
        pattern = r"([1-3]?\s?[A-Za-z.]+)\s+(\d+):(\d+)(?:-(\d+))?"
        m = re.match(pattern, ref, re.IGNORECASE)

        if not m:
            return None

        book, chap, start, end = m.groups()
        book = self._normalize_book_name(book)

        if book not in self.bible:
            return None

        try:
            chap_num = int(chap)
            start_num = int(start)
            end_num = int(end or start)
        except ValueError:
            return None

        # Basic logic check
        if start_num > end_num or chap_num <= 0 or start_num <= 0:
            return None

        return book, chap_num, start_num, end_num

    def get_verse(self, book: str, chapter: int, verse: int) -> Optional[str]:
        """Retrieves a verse using Hash Map lookups (DSA: O(1) average time complexity)."""
        try:
            return self.bible[book][str(chapter)][str(verse)]
        except KeyError:
            return None

    def _build_all_valid_refs(self):
        """Builds an Array (List) of all valid references for efficient random selection in quiz (DSA: O(N) build, O(1) random access)."""
        if self._all_valid_refs is None:
            refs: List[str] = []
            for book, chapters in self.bible.items():
                for chap_num, verses in chapters.items():
                    for verse_num in verses.keys():
                        refs.append(f"{book} {chap_num}:{verse_num}")
            self._all_valid_refs = refs
