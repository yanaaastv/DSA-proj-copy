import re
from collections import OrderedDict
from ui import Colors


class SearchEngineMixin:
    def search_bible(self, query: str):
        """Searches the entire Bible for a keyword (DSA: Implicitly optimized substring search)."""

        self._print_header(f"🔍 Search Results for: '{query}'")
        self._progress_spinner(duration=0.5)
        highlight_color = Colors.QUIZ

        case_sensitive = self.case_sensitive

        words = re.findall(r"\w+", query if case_sensitive else query.lower())
        phrase_query = query if len(words) > 1 else None

        results = OrderedDict()
        seen = set()

        for book, chapters in self.bible.items():
            for chap_num, verses in chapters.items():
                for verse_num, text in verses.items():
                    ref = f"{book} {chap_num}:{verse_num}"
                    if ref in seen:
                        continue
                    text_check = text if case_sensitive else text.lower()
                    phrase_found = False

                    # Checks if the verse match the exact phrase (whole phrase as substring with word boundaries)

                    if phrase_query:
                        regex_phrase = r"\b" + re.escape(phrase_query) + r"\b"
                        phrase_found = (
                            re.search(
                                regex_phrase,
                                text_check,
                                0 if case_sensitive else re.IGNORECASE,
                            )
                            is not None
                        )

                    # Does the verse contain all words (as whole words)?
                    all_words_found = (
                        all(
                            re.search(
                                r"\b" + re.escape(word) + r"\b",
                                text_check,
                                0 if case_sensitive else re.IGNORECASE,
                            )
                            for word in words
                        )
                        if words
                        else False
                    )

                    # Only match/append if either phrase is found or all words found
                    if phrase_found or all_words_found:

                        highlighted_text = text

                        if phrase_found and phrase_query:
                            highlighted_text = re.sub(
                                r"\b" + re.escape(phrase_query) + r"\b",
                                f"{highlight_color}{Colors.BOLD}{phrase_query}{Colors.ENDC}",
                                highlighted_text,
                                flags=0 if case_sensitive else re.IGNORECASE,
                            )
                        for word in set(words):
                            highlighted_text = re.sub(
                                r"\b" + re.escape(word) + r"\b",
                                f"{highlight_color}{Colors.BOLD}{word}{Colors.ENDC}",
                                highlighted_text,
                                flags=0 if case_sensitive else re.IGNORECASE,
                            )
                        results[ref] = highlighted_text
                        seen.add(ref)

        if not results:
            print(f"{Colors.RED}\n⚠️ No matching verses found.\n{Colors.ENDC}")
            return

        # Display like screenshot: Reference and full highlighted text, well aligned
        rows_for_table = list(results.items())
        self._format_table(rows_for_table, ["Reference", "Verse Text"])
        self._view_full_text_prompt(
            results, "Enter Reference to view FULL highlighted text"
        )
