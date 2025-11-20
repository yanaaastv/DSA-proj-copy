import random
from ui import Colors


class QuizEngineMixin:
    def verse_of_the_day(self):
        from datetime import datetime

        today = datetime.now().strftime("%Y-%m-%d")

        data = self._load_votd()

        if data.get("date") == today:
            # Already have today's verse — show it again
            self._print_header("🌞 VERSE OF THE DAY")
            print(f"📜 {data['reference']}\n")
            print(f"   {Colors.BOLD}{data['text']}{Colors.ENDC}\n")
            return

        # Otherwise generate a new verse
        self._print_header("🌞 VERSE OF THE DAY")

        book = random.choice(list(self.bible.keys()))
        chapter = random.choice(list(self.bible[book].keys()))
        verse = random.choice(list(self.bible[book][chapter].keys()))
        text = self.bible[book][chapter][verse]

        ref = f"{book} {chapter}:{verse}"

        print(f"📜 {ref}\n")
        print(f"   {Colors.BOLD}{text}{Colors.ENDC}\n")

        # Save this as today's verse
        new_data = {"date": today, "reference": ref, "text": text}
        self._save_votd(new_data)

    def random_verse_logic(self, save_prompt=False):
        """Picks a single random verse."""
        try:
            book = random.choice(list(self.bible.keys()))
            chapter = random.choice(list(self.bible[book].keys()))
            verse = random.choice(list(self.bible[book][chapter].keys()))
            text = self.bible[book][chapter][verse]

            ref = f"{book} {chapter}:{verse}"
            print(f"📜 {ref}\n")
            print(f"   {Colors.BOLD}{text}\n")

            if save_prompt:
                save = (
                    input(
                        f"{Colors.BOLD}Add this verse to bookmarks? (y/n): {Colors.ENDC}"
                    )
                    .lower()
                    .strip()
                )
                if save == "y":
                    self._add_bookmark(book, int(chapter), int(verse), text)

        except IndexError:
            print(f"{Colors.RED}❌ ERROR: Bible structure is invalid.{Colors.ENDC}")

    def flashcard_mode(self):
        """Interactive Flashcard Quiz Mode with persistence (BUG FIXED)."""

        self._build_all_valid_refs()
        if not self._all_valid_refs:
            self._print_header("🧠 FLASHCARD QUIZ MODE")
            print(
                f"{Colors.RED}❌ Cannot start quiz: No valid verses found in the Bible data.{Colors.ENDC}"
            )
            return

        round_count = 0
        while True:  # Main quiz loop
            round_count += 1
            self._print_header("🧠 FLASHCARD QUIZ MODE")
            print(
                f"{Colors.QUIZ}Guess the Book, Chapter, and Verse from the choices below. Round {round_count}{Colors.ENDC}\n"
            )

            # 1. Select correct reference
            correct_ref = random.choice(self._all_valid_refs)
            parsed_ref = self._parse_reference(correct_ref)
            if not parsed_ref:
                continue  # Should not happen
            book, chap, verse, _ = parsed_ref
            text = self.get_verse(book, chap, verse)

            # 2. Generate false choices (DSA: random.sample from the array)
            all_refs_excluding_correct = [
                r for r in self._all_valid_refs if r != correct_ref
            ]
            num_false_choices = min(3, len(all_refs_excluding_correct))
            false_refs = random.sample(all_refs_excluding_correct, num_false_choices)

            # 3. Combine and shuffle choices
            choices = [correct_ref] + false_refs
            random.shuffle(choices)

            # 4. Display prompt
            print(f"{Colors.BOLD}--- THE VERSE SNIPPET ---{Colors.ENDC}")
            snippet = (
                text.strip()[:150] + "..." if len(text.strip()) > 150 else text.strip()
            )
            print(f'{Colors.QUIZ}"{snippet}"{Colors.ENDC}')
            print(f"{Colors.BOLD}-------------------------{Colors.ENDC}")

            print("\nCHOOSE THE CORRECT REFERENCE:")
            for i, ref in enumerate(choices, 1):
                print(f"   {i}. {ref}")

            print("\n" + "=" * 30)

            # --- User Input Loop ---
            while True:
                try:
                    user_input = input(
                        f"{Colors.BOLD}Enter choice number (1-{len(choices)} or 0 to quit): {Colors.ENDC}"
                    ).strip()
                    choice_index = int(user_input)

                    if choice_index == 0:
                        print("\nQuiz terminated. Study up and come back!")
                        return  # Exit the function

                    if 1 <= choice_index <= len(choices):
                        chosen_ref = choices[choice_index - 1]

                        if chosen_ref == correct_ref:
                            print(
                                f"\n{Colors.GREEN}✅ CORRECT! The verse is {Colors.BOLD}{correct_ref}{Colors.ENDC}{Colors.GREEN}.{Colors.ENDC}"
                            )
                        else:
                            print(
                                f"\n{Colors.RED}❌ INCORRECT. You chose {Colors.BOLD}{chosen_ref}{Colors.ENDC}{Colors.RED}.{Colors.ENDC}"
                            )
                            print(
                                f"The correct verse is {Colors.BOLD}{correct_ref}{Colors.ENDC}."
                            )
                        break
                    else:
                        print(f"{Colors.RED}⚠️ Invalid choice number.{Colors.ENDC}")
                except ValueError:
                    print(
                        f"{Colors.RED}⚠️ Invalid input. Please enter a number.{Colors.ENDC}"
                    )

            # --- Continue Prompt ---
            print("\n" + "=" * 30)
            continue_quiz = (
                input(
                    f"{Colors.BOLD}Do you want to continue to the next round? (y/n): {Colors.ENDC}"
                )
                .lower()
                .strip()
            )
            if continue_quiz != "y":
                print(f"{Colors.BOLD}Quiz ended. Great job, Word Warrior!{Colors.ENDC}")
                break  # Break the main quiz loop
