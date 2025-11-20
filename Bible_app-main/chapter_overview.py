import sys
from ui import Colors


class ChapterOverviewMixin:
    def view_history(self):
        self._print_header("🕘 SEARCH AND REFERENCE HISTORY")

        if not self.search_history:
            print("No search or reference history yet.\n")
            return

        print("Last 15 entries (Newest at the bottom):\n")
        # DSA: List slicing for efficient "most recent" view
        for i, q in enumerate(self.search_history[-15:], 1):
            print(f"{i}. {q}")
        print()

    def _display_chapter_overview(self, book: str, chapter: int):
        """
        Displays an interactive, paginated overview of a chapter's verses.
        This provides a structured UX for browsing.
        """
        try:
            chap_data = self.bible[book][str(chapter)]

            # DSA: Keys are extracted into a list for ordered iteration (Array behavior)
            verse_numbers = [int(v) for v in chap_data.keys()]
            if not verse_numbers:
                print(
                    f"{Colors.RED}❌ Chapter {chapter} is empty or invalid.{Colors.ENDC}"
                )
                return

            self._print_header(f"📚 {book} - Chapter {chapter} Overview")

            # --- Unique UI Element: Verse Navigator ---
            print(f"{Colors.QUIZ}Total Verses: {len(verse_numbers)}{Colors.ENDC}")
            print(
                f"{Colors.HEADER}=" * 20
                + f"{Colors.BOLD} VERSE MAP {Colors.ENDC}{Colors.HEADER}"
                + "=" * 20
                + Colors.ENDC
            )

            line_count = 0
            for i, v_num in enumerate(verse_numbers, 1):

                # Highlight bookmarked verses (UI/UX)
                ref_str = f"{book} {chapter}:{v_num}"
                color = Colors.GREEN if ref_str in self.bookmarks else Colors.ENDC

                # zfill(2) for clean alignment
                sys.stdout.write(
                    f" {color}{Colors.BOLD}{str(v_num).zfill(2)}{Colors.ENDC}"
                )

                line_count += 1
                if line_count % 10 == 0 or i == len(verse_numbers):
                    sys.stdout.write("\n")

            print(f"{Colors.HEADER}=" * 51 + Colors.ENDC)

            # --- UX: Interactive Prompt ---
            while True:
                # Combined command for simplicity: '1' or '1-5' or 'q'

                cmd = input(
                    f"{Colors.BOLD}Enter Verse(s) (e.g., 5 or 5-8) or (Q)uit: {Colors.ENDC}"
                ).strip()

                if cmd.lower() in ("q", "quit"):
                    break

                full_ref_cmd = f"{book} {chapter}:{cmd}"
                parsed_ref = self._parse_reference(full_ref_cmd)

                if parsed_ref:
                    # Use the existing display_reference logic
                    self.display_reference(full_ref_cmd, context=False)

                    # After showing the verse, re-display the navigator prompt
                    print(f"\n{Colors.HEADER}" * 51 + Colors.ENDC)
                else:
                    print(
                        f"{Colors.RED}❌ Invalid verse number or range. Try just the verse number(s).{Colors.ENDC}"
                    )

        except KeyError:
            print(f"{Colors.RED}❌ Invalid chapter: {book} {chapter}{Colors.ENDC}")
