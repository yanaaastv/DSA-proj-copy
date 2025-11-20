import os
import sys
import time
import shutil
import re
import textwrap


# Define ANSI Color Codes for terminal colors
class Colors:
    """Class to hold ANSI color codes for terminal output."""

    HEADER = "\033[96m"  # Cyan for main headers/borders
    QUIZ = "\033[93m"  # Yellow for quiz prompts/highlights
    GREEN = "\033[92m"  # Green for success/correct answers
    RED = "\033[91m"  # Red for errors/incorrect answers
    BOLD = "\033[1m"
    ENDC = "\033[0m"  # Reset color


class UIMixin:
    @staticmethod
    def _clear_screen():
        """Clears the console for better display."""
        os.system("cls" if os.name == "nt" else "clear")

    def _print_header(self, title: str, max_width: int = 50):
        """Prints a standardized header with a dynamic banner."""
        self._clear_screen()
        term_width = shutil.get_terminal_size((80, 20)).columns
        width = min(term_width, max_width)
        banner_line = Colors.HEADER + "=" * width + Colors.ENDC
        title_clean = title.strip()
        center_line = (
            Colors.HEADER + Colors.BOLD + title_clean.center(width) + Colors.ENDC
        )

        print(banner_line)
        print(center_line)
        print(banner_line + "\n")

    def _progress_spinner(self, duration=0.5):
        """Displays a simple, animated spinner for short operations."""
        spinner = ["|", "/", "-", "\\"]
        start_time = time.time()
        sys.stdout.write(f"\n{Colors.QUIZ}Searching... {Colors.ENDC}")
        sys.stdout.flush()

        while time.time() - start_time < duration:
            for spin in spinner:
                sys.stdout.write(f"\r{Colors.QUIZ}Searching... {Colors.ENDC}{spin}")
                sys.stdout.flush()
                time.sleep(0.1)

        sys.stdout.write("\r" + " " * 30 + "\r")
        sys.stdout.flush()

    @staticmethod
    def _format_table(rows, headers):
        # Get the current terminal size
        width = shutil.get_terminal_size((80, 20)).columns

        # Column widths
        col1_width = max(
            15, len(headers[0]), max((len(str(row[0])) for row in rows), default=0)
        )
        col2_width = max(
            width - col1_width - 7, 20
        )  # 7 for box/padding, min 20 for verse

        def strip_ansi(text):
            """Remove ANSI color codes for true length calculation."""
            ansi_escape = re.compile(r"(?:\x1B[@-_][0-?]*[ -/]*[@-~])")
            return ansi_escape.sub("", text)

        top_rule = "-" * (col1_width + col2_width + 5)
        header_rule = "-" * (col1_width + 1) + "+" + "-" * (col2_width + 2)

        print(top_rule)
        print(f"{headers[0].ljust(col1_width)} | {headers[1].ljust(col2_width)}")
        print(header_rule)

        if not rows:
            print(" " * col1_width + " | " + " " * col2_width)
        else:
            for ref, verse in rows:
                wrapped_lines = textwrap.wrap(str(verse), width=col2_width)
                if not wrapped_lines:
                    wrapped_lines = [""]

                print(
                    f"{str(ref).ljust(col1_width)} | {wrapped_lines[0].ljust(col2_width)}"
                )

                for line in wrapped_lines[1:]:
                    padding = col2_width - len(strip_ansi(line))
                    print(" " * col1_width + " | " + line + (" " * padding))

        print(top_rule + "\n")

    def _view_full_text_prompt(self, source, prompt_text: str):
        """Asks the user to choose a reference to view the full text from a list of references."""

        def normalize_ref(s):
            match = re.match(
                r"([1-3]?\s?[a-zA-Z.]+)\s*(\d+):(\d+)", s.strip(), re.IGNORECASE
            )
            if not match:
                return s.strip().lower().replace(" ", "").replace(".", "")
            book, chap, verse = match.groups()
            book = self._normalize_book_name(book)
            return f"{book} {int(chap)}:{int(verse)}"

        src_norm = {normalize_ref(ref): ref for ref in source.keys()}

        while True:
            ref_to_view = input(
                f"{Colors.BOLD}{prompt_text} (e.g., John 3:16 or skip): {Colors.ENDC}"
            ).strip()
            if ref_to_view.lower() in ("skip", ""):
                return

            norm_ref = normalize_ref(ref_to_view)
            real_ref = src_norm.get(norm_ref)
            if real_ref and real_ref in source:
                text = source[real_ref]
                print("\n" + "=" * 60)
                print(f"{Colors.BOLD}{real_ref.upper()} - FULL TEXT:{Colors.ENDC}")
                print("=" * 60)
                print(text + "\n")

                # Bookmark improved behavior:
                if source is self.bookmarks:
                    while True:
                        choice = input(
                            f"{Colors.BOLD}[1] Delete this bookmark or [2] to Exit: {Colors.ENDC}"
                        ).strip()
                        if choice == "1":
                            if real_ref in self.bookmarks:
                                del self.bookmarks[real_ref]
                                self._save_bookmarks()
                                print(
                                    f"\n{Colors.GREEN}🗑️ Successfully deleted bookmark: {Colors.BOLD}{real_ref}{Colors.ENDC}{Colors.GREEN}{Colors.ENDC}\n"
                                )
                            else:
                                print(
                                    f"\n{Colors.RED}⚠️ Bookmark {Colors.BOLD}{real_ref}{Colors.ENDC}{Colors.RED} not found.{Colors.ENDC}\n"
                                )
                            break
                        elif choice == "2":
                            break
                        else:
                            print(
                                f"{Colors.RED}⚠️ Invalid choice. Enter 1 or 2.{Colors.ENDC}"
                            )
                else:
                    # Keep existing behavior for non-bookmark sources (allow adding)
                    add = (
                        input(
                            f"{Colors.BOLD}Add this verse to bookmarks? (y/n): {Colors.ENDC}"
                        )
                        .lower()
                        .strip()
                    )
                    if add == "y":
                        parsed = self._parse_reference(real_ref)
                        if parsed:
                            book, chap, start, end = parsed
                            self._add_reference_to_bookmarks(book, chap, start, end)
                break
            else:
                print(
                    f"{Colors.RED}⚠️ Reference '{ref_to_view}' not found in the current list.{Colors.ENDC}"
                )
