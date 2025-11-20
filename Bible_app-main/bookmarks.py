from ui import Colors


class BookmarksMixin:
    def _add_bookmark(self, book: str, chapter: int, verse: int, text: str):
        """Internal function to add a single verse to bookmarks."""
        ref = f"{book} {chapter}:{verse}"
        self.bookmarks[ref] = text
        self._save_bookmarks()
        print(f"{Colors.GREEN}⭐ Added to bookmarks: {ref}{Colors.ENDC}")

    def _add_reference_to_bookmarks(
        self, book: str, chapter: int, start: int, end: int
    ):
        """Adds a range of verses to bookmarks."""
        for v in range(start, end + 1):
            text = self.get_verse(book, chapter, v)
            if text:
                self._add_bookmark(book, chapter, v, text)
            else:
                print(
                    f"{Colors.RED}❌ Warning: Verse {book} {chapter}:{v} not found. Skipped.{Colors.ENDC}"
                )

    def view_bookmarks(self):
        self._print_header("⭐ BOOKMARKED VERSES")
        if not self.bookmarks:
            print("No bookmarks yet. Time to find your favorite verse!\n")
            return

        # Prepare for table display, truncating text
        rows = [(ref, txt) for ref, txt in self.bookmarks.items()]
        self._format_table(rows, ["Reference", "Text (Excerpt)"])

        # Full Text Choice
        self._view_full_text_prompt(
            self.bookmarks, "Enter Reference to view FULL text from BOOKMARKS"
        )

    def delete_bookmark(self):
        self._print_header("🗑️ DELETE A BOOKMARK")
        rows = [(ref, txt) for ref, txt in self.bookmarks.items()]
        self._format_table(rows, ["Reference", "Text (Excerpt)"])
        if not self.bookmarks:
            return

        ref_to_delete = input(
            f"\n{Colors.BOLD}Enter a reference to delete (e.g. John 3:16): {Colors.ENDC}"
        ).strip()

        parsed = self._parse_reference(ref_to_delete)
        if parsed:
            book, chap, start, end = parsed
            normalized_ref = f"{book} {chap}:{start}"
        else:
            # attempt to find a key whose normalized form matches the input loosely
            def norm_key(k):
                p = self._parse_reference(k)
                if p:
                    b, ch, st, _ = p
                    return f"{b} {ch}:{st}"
                return k.strip()

            input_norm = ref_to_delete.strip()
            found = None
            for k in self.bookmarks.keys():
                if (
                    norm_key(k).lower() == input_norm.lower()
                    or k.lower() == input_norm.lower()
                ):
                    found = k
                    break
            normalized_ref = found if found else ref_to_delete.strip()

        if normalized_ref in self.bookmarks:
            del self.bookmarks[
                normalized_ref
            ]  # DSA: Hash Map deletion is O(1) average time
            self._save_bookmarks()
            print(
                f"\n{Colors.GREEN}🗑️ Successfully removed {Colors.BOLD}{normalized_ref}{Colors.ENDC}{Colors.GREEN} from bookmarks.{Colors.ENDC}"
            )
        else:
            print(
                f"\n{Colors.RED}⚠️ Reference {Colors.BOLD}{ref_to_delete}{Colors.ENDC}{Colors.RED} not found in your bookmarks.{Colors.ENDC}"
            )
