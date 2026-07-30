import random
import tkinter as tk
from tkinter import messagebox


# 1.DATA SECTION


categories = {
    "Yummy Bites": {
        "Easy": ["Pizza", "Burger", "Pasta", "Koshary", "Shawarma", "Falafel", "Kebab"],
        "Medium": ["Molokhia", "Kabsa", "Béchamel", "Grilled Fish", "Seafood", "Shish Taouk"],
        "Hard": ["Pigeon", "Mombar", "Fteer Meshaltet", "Hawawshi", "Sushi"],
    },
    "Around Town": {
        "Easy": ["School", "Hospital", "Restaurant", "Beach", "Zoo", "Cinema", "Hotel"],
        "Medium": ["Museum", "Library", "Airport", "University", "Supermarket", "Gym", "Pharmacy"],
        "Hard": ["Parliament", "Castle", "Theater", "Police Station", "Train Station", "Amusement Park"],
    },
    "Wild Life": {
        "Easy": ["Lion", "Tiger", "Elephant", "Monkey", "Rabbit", "Bear", "Fox"],
        "Medium": ["Giraffe", "Wolf", "Camel", "Penguin", "Zebra", "Owl", "Crocodile"],
        "Hard": ["Hippo", "Kangaroo", "Panda", "Cheetah", "Dolphin", "Eagle"],
    },
    "Style Vault": {
        "Easy": ["T-Shirt", "Jeans", "Dress", "Hat", "Socks", "Boots", "Sneakers"],
        "Medium": ["Jacket", "Coat", "Skirt", "Shirt", "Sweater", "Shorts", "Scarf"],
        "Hard": ["Suit", "Hoodie", "Pyjamas", "Gloves", "Heels", "Belt"],
    },
    "World Tour": {
        "Easy": ["Egypt", "Japan", "France", "Italy", "USA", "England", "China"],
        "Medium": ["Saudi Arabia", "UAE", "Turkey", "Spain", "Germany", "India", "Canada"],
        "Hard": ["Brazil", "Russia", "Morocco", "Tunisia", "Australia", "Greece"],
    },
    "Hidden Items": {
        "Easy": ["Key", "Pen", "Book", "Ring", "Wallet", "Mobile Phone"],
        "Medium": ["Laptop", "Headphones", "Camera", "Backpack", "Charger"],
        "Hard": ["Watch", "Sunglasses", "Perfume", "Umbrella"],
    },
}


# 2.BACKEND CLASSES

class Player:
    def __init__(self, name):
        self.name = name
        self.is_imposter = False
        self.word = ""
        self.vote = None
        self.votes_received = 0
        self.score = 0


class Game:
    def __init__(self):
        self.restart()

    def restart(self):
        self.players = []
        self.category = ""
        self.level = ""
        self.secret_word = ""
        self.imposter = []
        self.num_imposters = 0
        self.num_players = 0
        self.current_round = 1

    def set_round(self, data, level):
        if data in categories and level in categories[data]:
            self.category = data
            self.level = level
            self.secret_word = random.choice(categories[self.category][self.level])
            return True
        else:
            return False

    def add_players(self, names_list, num_imposters):
        self.players = [Player(name) for name in names_list]
        self.num_players = len(self.players)
        self.num_imposters = num_imposters

    def assign_roles(self):
        if self.num_imposters > self.num_players:
            return False

        for player in self.players:
            player.word = self.secret_word
            player.is_imposter = False

        self.imposter = random.sample(self.players, self.num_imposters)

        for spy in self.imposter:
            spy.is_imposter = True
            spy.word = "You are the Imposter!"
        return True

    def vote(self, voter_name, voted_name):
        for player in self.players:
            if player.name == voter_name:
                player.vote = voted_name
            if player.name == voted_name:
                player.votes_received += 1

    def loser(self):
        voted_out = max(player.votes_received for player in self.players)
        return [player for player in self.players if player.votes_received == voted_out]

    def update_scores_citizens_win(self):
        for player in self.players:
            if not player.is_imposter:
                player.score += 100

    def update_scores_imposter_wins(self):
        for player in self.players:
            if player.is_imposter:
                player.score += 100

    def reset_votes(self):
        for player in self.players:
            player.votes_received = 0
            player.vote = None

    def prepare_next_round(self):
        self.secret_word = ""
        self.imposter = []
        for player in self.players:
            player.word = ""
            player.is_imposter = False
            player.votes_received = 0
            player.vote = None
        self.current_round += 1

    def reset_game(self):
        self.restart()

    def get_word_options(self, count=4):
        all_words = categories[self.category][self.level]
        other_words = [w for w in all_words if w != self.secret_word]
        
        sample_count = min(count - 1, len(other_words))
        options = random.sample(other_words, sample_count)
        options.append(self.secret_word)
        random.shuffle(options)
        return options

    def get_imposter_names(self):
        return ", ".join([p.name for p in self.imposter])



# 3.FRONTEND (GUI CLASS)


BACKGROUND = "#1E1E2F"
CARD = "#2C2C54"
BUTTON = "#6C5CE7"
BUTTON_HOVER = "#5848C2"
TEXT = "#FFFFFF"


class ImposterGUI:
    def __init__(self):
        self.game = Game()

        self.selected_category = ""
        self.selected_level = ""
        self.player_buttons = []
        self.current_voter = 0

        self.root = tk.Tk()
        self.root.title("Imposter Game")
        self.root.geometry("1100x750")
        self.root.configure(bg=BACKGROUND)
        self.root.resizable(True, True)

        self.main_window()

        self.root.mainloop()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def button_hover(self, button):
        button.bind("<Enter>", lambda event: button.config(bg=BUTTON_HOVER))
        button.bind("<Leave>", lambda event: button.config(bg=BUTTON))

    def show_warning(self, message):
        win = tk.Toplevel(self.root)
        win.title("Warning")
        win.geometry("500x300")
        win.configure(bg=BACKGROUND)
        win.resizable(False, False)

        win.transient(self.root)
        win.grab_set()

        card = tk.Frame(win, bg=CARD, bd=2, relief="ridge")
        card.place(relx=0.5, rely=0.5, anchor="center", width=440, height=240)

        icon = tk.Label(card, text="⚠", font=("Segoe UI Emoji", 48), bg=CARD, fg="#FFD54F")
        icon.pack(pady=(10, 0))

        title = tk.Label(card, text="WARNING", font=("Segoe UI", 18, "bold"), bg=CARD, fg="white")
        title.pack()

        msg = tk.Label(card, text=message, font=("Segoe UI", 13), bg=CARD, fg="white", wraplength=380)
        msg.pack(pady=10)

        ok = tk.Button(
            card, text="OK", width=14, bg=BUTTON, fg="white", font=("Segoe UI", 12, "bold"), cursor="hand2", command=win.destroy
        )
        ok.pack(pady=10)
        self.button_hover(ok)

    def how_to_play(self):
        messagebox.showinfo(
            "How To Play",
            "1. Choose a Category & Difficulty.\n\n"
            "2. Add Players.\n\n"
            "3. Every player gets the secret word except the Imposter.\n\n"
            "4. Discuss together and vote for the Imposter.\n\n"
            "5. If Imposter is caught, they get ONE CHANCE to guess the secret word right away to steal 100 pts!",
        )

    def main_window(self):
        self.game.reset_game()
        self.clear_window()

        title = tk.Label(self.root, text="🎭 IMPOSTER GAME", bg=BACKGROUND, fg=TEXT, font=("Segoe UI", 36, "bold"))
        title.pack(pady=(40, 10))

        subtitle = tk.Label(
            self.root, text="Find The Imposter Before It's Too Late!", bg=BACKGROUND, fg="lightgray", font=("Segoe UI", 18)
        )
        subtitle.pack(pady=(0, 30))

        card = tk.Frame(self.root, bg=CARD, width=500, height=420, bd=3, relief="ridge")
        card.pack()
        card.pack_propagate(False)

        start_btn = tk.Button(
            card,
            text="▶ Start Game",
            width=20,
            bg=BUTTON,
            fg="white",
            font=("Segoe UI", 16, "bold"),
            bd=0,
            cursor="hand2",
            command=self.category_window,
        )
        start_btn.pack(pady=(45, 20), ipady=10)
        self.button_hover(start_btn)

        how_btn = tk.Button(
            card,
            text="📖 How To Play",
            width=20,
            bg=BUTTON,
            fg="white",
            font=("Segoe UI", 16, "bold"),
            bd=0,
            cursor="hand2",
            command=self.how_to_play,
        )
        how_btn.pack(pady=15, ipady=10)
        self.button_hover(how_btn)

        exit_btn = tk.Button(
            card,
            text="❌ Exit",
            width=20,
            bg=BUTTON,
            fg="white",
            font=("Segoe UI", 16, "bold"),
            bd=0,
            cursor="hand2",
            command=self.root.destroy,
        )
        exit_btn.pack(pady=15, ipady=10)
        self.button_hover(exit_btn)

        footer = tk.Label(self.root, text="Version 1.0", bg=BACKGROUND, fg="gray", font=("Segoe UI", 12))
        footer.pack(side="bottom", pady=20)

    def category_window(self):
        self.clear_window()
        self.selected_category = ""
        self.selected_level = ""

        round_num = self.game.current_round
        title = tk.Label(
            self.root, text=f"Round {round_num}: Choose Category", bg=BACKGROUND, fg="white", font=("Segoe UI", 28, "bold")
        )
        title.pack(pady=20)

        self.cards_frame = tk.Frame(self.root, bg=BACKGROUND)
        self.cards_frame.pack(pady=10)

        self.category_buttons = {}
        icons = {
            "Yummy Bites": "🍔",
            "Around Town": "🏙️",
            "Wild Life": "🦁",
            "Style Vault": "👕",
            "World Tour": "🌍",
            "Hidden Items": "🔍",
        }

        row = 0
        col = 0
        for category in categories:
            btn = tk.Button(
                self.cards_frame,
                text=f"{icons[category]}\n\n{category}",
                font=("Segoe UI", 14, "bold"),
                width=18,
                height=4,
                bg=CARD,
                fg="white",
                bd=2,
                relief="ridge",
                cursor="hand2",
                command=lambda c=category: self.select_category(c),
            )
            btn.grid(row=row, column=col, padx=15, pady=12)
            self.category_buttons[category] = btn

            col += 1
            if col == 3:
                col = 0
                row += 1

        difficulty_title = tk.Label(
            self.root, text="Choose Difficulty", bg=BACKGROUND, fg="white", font=("Segoe UI", 20, "bold")
        )
        difficulty_title.pack(pady=(20, 10))

        self.level_frame = tk.Frame(self.root, bg=BACKGROUND)
        self.level_frame.pack()

        self.level_buttons = {}
        for level in ["Easy", "Medium", "Hard"]:
            btn = tk.Button(
                self.level_frame,
                text=level,
                width=14,
                bg=CARD,
                fg="white",
                font=("Segoe UI", 14, "bold"),
                cursor="hand2",
                command=lambda l=level: self.select_level(l),
            )
            btn.pack(side="left", padx=15, ipady=8)
            self.level_buttons[level] = btn

        bottom = tk.Frame(self.root, bg=BACKGROUND)
        bottom.pack(pady=25)

        back_btn = tk.Button(
            bottom,
            text="⬅ Main Menu",
            width=14,
            bg=BUTTON,
            fg="white",
            font=("Segoe UI", 13, "bold"),
            cursor="hand2",
            command=self.main_window,
        )
        back_btn.pack(side="left", padx=20, ipady=8)
        self.button_hover(back_btn)

        next_btn = tk.Button(
            bottom,
            text="Next ➜",
            width=14,
            bg=BUTTON,
            fg="white",
            font=("Segoe UI", 13, "bold"),
            cursor="hand2",
            command=self.next_category,
        )
        next_btn.pack(side="left", padx=20, ipady=8)
        self.button_hover(next_btn)

    def select_category(self, category):
        self.selected_category = category
        for btn in self.category_buttons.values():
            btn.config(bg=CARD)
        self.category_buttons[category].config(bg=BUTTON)

    def select_level(self, level):
        self.selected_level = level
        for btn in self.level_buttons.values():
            btn.config(bg=CARD)
        self.level_buttons[level].config(bg=BUTTON)

    def next_category(self):
        if self.selected_category == "":
            self.show_warning("Please choose a category.")
            return

        if self.selected_level == "":
            self.show_warning("Please choose a difficulty.")
            return

        self.game.set_round(self.selected_category, self.selected_level)

        if len(self.game.players) >= 3:
            self.game.assign_roles()
            self.current_player = 0
            self.current_voter = 0
            self.reveal_window()
        else:
            self.players_window()

    def players_window(self):
        self.clear_window()
        self.player_buttons = []

        title = tk.Label(self.root, text="Players Setup", bg=BACKGROUND, fg="white", font=("Segoe UI", 28, "bold"))
        title.pack(pady=25)

        top_frame = tk.Frame(self.root, bg=BACKGROUND)
        top_frame.pack(pady=15)

        self.player_entry = tk.Entry(top_frame, width=22, font=("Segoe UI", 16))
        self.player_entry.pack(side="left", padx=10, ipady=5)

        add_btn = tk.Button(
            top_frame,
            text="➕ Add",
            width=10,
            bg=BUTTON,
            fg="white",
            font=("Segoe UI", 13, "bold"),
            cursor="hand2",
            command=self.add_player,
        )
        add_btn.pack(side="left", ipady=3)
        self.button_hover(add_btn)

        self.players_frame = tk.Frame(self.root, bg=BACKGROUND)
        self.players_frame.pack(pady=15)

        imp_frame = tk.Frame(self.root, bg=BACKGROUND)
        imp_frame.pack(pady=15)

        tk.Label(
            imp_frame, text="Number of Imposters", bg=BACKGROUND, fg="white", font=("Segoe UI", 16, "bold")
        ).pack(side="left", padx=15)

        self.imposter_spin = tk.Spinbox(imp_frame, from_=1, to=5, width=5, font=("Segoe UI", 16))
        self.imposter_spin.pack(side="left")

        bottom = tk.Frame(self.root, bg=BACKGROUND)
        bottom.pack(pady=30)

        back_btn = tk.Button(
            bottom,
            text="⬅ Back",
            width=16,
            bg=BUTTON,
            fg="white",
            font=("Segoe UI", 13, "bold"),
            cursor="hand2",
            command=self.category_window,
        )
        back_btn.pack(side="left", padx=20, ipady=8)
        self.button_hover(back_btn)

        next_btn = tk.Button(
            bottom,
            text="Start Round ➜",
            width=16,
            bg=BUTTON,
            fg="white",
            font=("Segoe UI", 13, "bold"),
            cursor="hand2",
            command=self.next_players,
        )
        next_btn.pack(side="left", padx=20, ipady=8)
        self.button_hover(next_btn)

    def add_player(self):
        name = self.player_entry.get().strip()
        if name == "":
            self.show_warning("Please enter a player name.")
            return

        player_frame = tk.Frame(self.players_frame, bg=BACKGROUND)
        player_frame.pack(pady=5)

        name_btn = tk.Button(
            player_frame, text=name, width=20, bg=BUTTON, fg="white", font=("Segoe UI", 13, "bold")
        )
        name_btn.pack(side="left", padx=5, ipady=4)

        delete_btn = tk.Button(
            player_frame,
            text="❌",
            bg="#C0392B",
            fg="white",
            font=("Segoe UI", 11, "bold"),
            command=lambda f=player_frame: self.delete_player(f),
        )
        delete_btn.pack(side="left", ipady=4)

        self.player_buttons.append((name, player_frame))
        self.player_entry.delete(0, tk.END)

    def delete_player(self, frame):
        for player in self.player_buttons:
            if player[1] == frame:
                self.player_buttons.remove(player)
                break
        frame.destroy()

    def next_players(self):
        players = [player[0] for player in self.player_buttons]

        if len(players) < 3:
            self.show_warning("Minimum 3 players required.")
            return

        imposters = int(self.imposter_spin.get())

        if imposters >= len(players):
            self.show_warning("Too many imposters.")
            return

        self.game.add_players(players, imposters)
        self.game.assign_roles()
        self.current_player = 0
        self.reveal_window()

    def reveal_window(self):
        self.clear_window()

        player = self.game.players[self.current_player]

        title = tk.Label(
            self.root,
            text=f"{player.name}'s Turn (Round {self.game.current_round})",
            bg=BACKGROUND,
            fg="white",
            font=("Segoe UI", 28, "bold"),
        )
        title.pack(pady=35)

        info = tk.Label(
            self.root, text="Make sure no one is watching!", bg=BACKGROUND, fg="white", font=("Segoe UI", 16)
        )
        info.pack()

        self.word_label = tk.Label(
            self.root, text="", bg=BACKGROUND, fg="#FFD54F", font=("Segoe UI", 32, "bold")
        )
        self.word_label.pack(pady=35)

        reveal_btn = tk.Button(
            self.root,
            text="Reveal Word",
            bg=BUTTON,
            fg="white",
            font=("Segoe UI", 14, "bold"),
            width=20,
            command=self.show_word,
        )
        reveal_btn.pack(pady=10, ipady=8)
        self.button_hover(reveal_btn)

        self.next_btn = tk.Button(
            self.root,
            text="Next Player",
            bg=BUTTON,
            fg="white",
            font=("Segoe UI", 14, "bold"),
            width=20,
            state="disabled",
            command=self.next_reveal,
        )
        self.next_btn.pack(pady=20, ipady=8)
        self.button_hover(self.next_btn)

    def show_word(self):
        player = self.game.players[self.current_player]

        if player.is_imposter:
            self.word_label.config(text="🕵 IMPOSTER", fg="#E74C3C")
        else:
            self.word_label.config(text=player.word, fg="#F1C40F")

        self.next_btn.config(state="normal")

    def next_reveal(self):
        self.current_player += 1

        if self.current_player >= len(self.game.players):
            self.current_voter = 0
            self.vote_window()
            return

        self.reveal_window()

    def vote_window(self):
        self.clear_window()

        title = tk.Label(self.root, text="Voting", bg=BACKGROUND, fg="white", font=("Segoe UI", 28, "bold"))
        title.pack(pady=20)

        current_player = self.game.players[self.current_voter]

        self.voter_label = tk.Label(
            self.root,
            text=f"{current_player.name}, it's your turn to vote.",
            bg=BACKGROUND,
            fg="white",
            font=("Segoe UI", 18),
        )
        self.voter_label.pack(pady=10)

        tk.Label(
            self.root, text="Who is the Imposter?", bg=BACKGROUND, fg="white", font=("Segoe UI", 20, "bold")
        ).pack(pady=20)

        buttons_frame = tk.Frame(self.root, bg=BACKGROUND)
        buttons_frame.pack()

        for player in self.game.players:
            if player.name == current_player.name:
                continue

            btn = tk.Button(
                buttons_frame,
                text=f"👤 {player.name}",
                width=24,
                bg=BUTTON,
                fg="white",
                font=("Segoe UI", 14, "bold"),
                cursor="hand2",
                command=lambda name=player.name: self.submit_vote(name),
            )
            btn.pack(pady=8, ipady=6)
            self.button_hover(btn)

    def submit_vote(self, voted_name):
        voter_name = self.game.players[self.current_voter].name
        self.game.vote(voter_name, voted_name)

        self.current_voter += 1

        if self.current_voter >= len(self.game.players):
            self.process_vote_results()
            return

        self.vote_window()

    def process_vote_results(self):
        losers = self.game.loser()

        if len(losers) > 1:
            self.tie_window()
            return

        voted_out = losers[0]
        actual_imposters = self.game.get_imposter_names()


        if voted_out.is_imposter:
            self.imposter_guess_window(voted_out)
        else:
            self.game.update_scores_imposter_wins()
            self.winner_window(
                result_text="😈 Imposter Wins! (+100 pts)", 
                winner_color="#E74C3C", 
                detail=f"❌ {voted_out.name} was voted out (INNOCENT)!\n\n🕵 The Real Imposter was: [{actual_imposters}]"
            )

    def imposter_guess_window(self, imposter_player):
        self.clear_window()

        title = tk.Label(
            self.root,
            text=f"🎯 YOU FOUND THE IMPOSTER!\n({imposter_player.name} was the Imposter)",
            bg=BACKGROUND,
            fg="#2ECC71",
            font=("Segoe UI", 24, "bold"),
        )
        title.pack(pady=15)

        subtitle = tk.Label(
            self.root,
            text=f"🕵 {imposter_player.name}, guess the Citizen's secret word to steal 100 points!",
            bg=BACKGROUND,
            fg="#FFD54F",
            font=("Segoe UI", 18, "bold"),
        )
        subtitle.pack(pady=10)

        words_frame = tk.Frame(self.root, bg=BACKGROUND)
        words_frame.pack(pady=15)

        word_options = self.game.get_word_options(count=4)

        for word in word_options:
            btn = tk.Button(
                words_frame,
                text=word,
                width=26,
                bg=CARD,
                fg="white",
                font=("Segoe UI", 15, "bold"),
                cursor="hand2",
                command=lambda w=word: self.check_imposter_guess(w, imposter_player),
            )
            btn.pack(pady=8, ipady=6)
            self.button_hover(btn)

    def check_imposter_guess(self, guessed_word, imposter_player):
        actual_imposters = self.game.get_imposter_names()
        if guessed_word == self.game.secret_word:
            self.game.update_scores_imposter_wins()
            self.winner_window(
                result_text="😈 Imposter Stole The Win! (+100 pts)",
                winner_color="#E74C3C",
                detail=f"🕵 Imposter ({actual_imposters}) correctly guessed the Citizen's word: '{self.game.secret_word}'!",
            )
        else:
            self.game.update_scores_citizens_win()
            self.winner_window(
                result_text="🎉 Citizens Win! (+100 pts)",
                winner_color="#2ECC71",
                detail=f"🕵 Imposter ({actual_imposters}) guessed wrong ('{guessed_word}').\n\nThe actual secret word was '{self.game.secret_word}'.",
            )

    def winner_window(self, result_text, winner_color, detail):
        self.clear_window()

        title = tk.Label(
            self.root,
            text=result_text,
            bg=BACKGROUND,
            fg=winner_color,
            font=("Segoe UI", 28, "bold"),
        )
        title.pack(pady=25)

        tk.Label(
            self.root,
            text=detail,
            bg=BACKGROUND,
            fg="white",
            font=("Segoe UI", 16),
            wraplength=800,
        ).pack(pady=10)

        scores = f"🏆 Score Board (After Round {self.game.current_round})\n\n"
        for player in self.game.players:
            scores += f"{player.name} : {player.score} pts\n"

        tk.Label(
            self.root,
            text=scores,
            bg=BACKGROUND,
            fg="white",
            font=("Segoe UI", 16),
        ).pack(pady=20)

        action_btn = tk.Button(
            self.root,
            text="🎮 Continue Playing?",
            width=24,
            bg=BUTTON,
            fg="white",
            font=("Segoe UI", 14, "bold"),
            cursor="hand2",
            command=self.ask_next_round_action,
        )
        action_btn.pack(pady=15, ipady=8)
        self.button_hover(action_btn)

    def tie_window(self):
        self.clear_window()

        title = tk.Label(
            self.root,
            text="⚖ IT'S A TIE!",
            bg=BACKGROUND,
            fg="#FFD54F",
            font=("Segoe UI", 28, "bold"),
        )
        title.pack(pady=35)

        tk.Label(
            self.root,
            text="Two or more players received\nthe same number of votes.",
            bg=BACKGROUND,
            fg="white",
            font=("Segoe UI", 16),
        ).pack(pady=15)

        vote_again = tk.Button(
            self.root,
            text="Vote Again",
            width=20,
            bg=BUTTON,
            fg="white",
            font=("Segoe UI", 14, "bold"),
            cursor="hand2",
            command=self.restart_vote,
        )
        vote_again.pack(pady=30, ipady=8)
        self.button_hover(vote_again)

    def restart_vote(self):
        self.game.reset_votes()
        self.current_voter = 0
        self.vote_window()

    def ask_next_round_action(self):
        win = tk.Toplevel(self.root)
        win.title("Next Round")
        win.geometry("500x320")
        win.configure(bg=BACKGROUND)
        win.resizable(False, False)

        win.transient(self.root)
        win.grab_set()

        card = tk.Frame(win, bg=CARD, bd=2, relief="ridge")
        card.place(relx=0.5, rely=0.5, anchor="center", width=450, height=270)

        title = tk.Label(
            card, text="Round Finished!", font=("Segoe UI", 18, "bold"), bg=CARD, fg="white"
        )
        title.pack(pady=(20, 5))

        msg = tk.Label(
            card,
            text="Do you want to continue playing?",
            font=("Segoe UI", 13),
            bg=CARD,
            fg="white",
        )
        msg.pack(pady=5)

        same_cat_btn = tk.Button(
            card,
            text="🔄 Same Category",
            width=26,
            bg=BUTTON,
            fg="white",
            font=("Segoe UI", 12, "bold"),
            cursor="hand2",
            command=lambda: [win.destroy(), self.play_same_category()],
        )
        same_cat_btn.pack(pady=8, ipady=3)
        self.button_hover(same_cat_btn)

        new_cat_btn = tk.Button(
            card,
            text="📂 Choose New Category",
            width=26,
            bg=BUTTON,
            fg="white",
            font=("Segoe UI", 12, "bold"),
            cursor="hand2",
            command=lambda: [win.destroy(), self.play_new_category()],
        )
        new_cat_btn.pack(pady=8, ipady=3)
        self.button_hover(new_cat_btn)

        finish_btn = tk.Button(
            card,
            text="❌ End Game (Main Menu)",
            width=26,
            bg="#C0392B",
            fg="white",
            font=("Segoe UI", 11, "bold"),
            cursor="hand2",
            command=lambda: [win.destroy(), self.main_window()],
        )
        finish_btn.pack(pady=5, ipady=3)

    def play_same_category(self):
        self.game.prepare_next_round()
        self.game.set_round(self.game.category, self.game.level)
        self.game.assign_roles()
        self.current_player = 0
        self.current_voter = 0
        self.reveal_window()

    def play_new_category(self):
        self.game.prepare_next_round()
        self.category_window()

if __name__ == "__main__":
    ImposterGUI()