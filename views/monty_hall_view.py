"""
views/monty_hall_view.py
Vue interactive complète pour le Paradoxe de Monty Hall.
Propose un mode jeu pas à pas avec portes interactives et une simulation Monte-Carlo de 10 000 parties.
"""

import threading
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Callable, Dict

from theme import THEME, enable_mousewheel_scroll
import core.monty_hall as mh


class MontyHallView(tk.Frame):
    """Vue interactive pour le Paradoxe de Monty Hall."""
    def __init__(self, parent, on_back_to_hub: Optional[Callable] = None):
        super().__init__(parent, bg=THEME["bg_main"])
        self.on_back_to_hub = on_back_to_hub

        # État du jeu pas à pas
        self.game = mh.start_new_game(3)
        self.stats = {
            "total_games": 0,
            "stay_wins": 0,
            "stay_total": 0,
            "switch_wins": 0,
            "switch_total": 0,
        }

        self.build_ui()
        self.render_doors()

    def build_ui(self):
        # 1. En-tête supérieur
        header = tk.Frame(self, bg=THEME["bg_card"], padx=20, pady=10, highlightthickness=1, highlightbackground=THEME["border"])
        header.pack(fill="x")

        if self.on_back_to_hub:
            btn_back = tk.Button(
                header,
                text="🏠 Hub des Paradoxes",
                font=("Segoe UI", 9, "bold"),
                bg=THEME["bg_card_alt"],
                fg=THEME["text_primary"],
                activebackground=THEME["blue"],
                activeforeground="#ffffff",
                relief="flat",
                padx=10, pady=4,
                cursor="hand2",
                command=self.on_back_to_hub
            )
            btn_back.pack(side="left", padx=(0, 15))

        tk.Label(
            header,
            text="🚪 LE PARADOXE DE MONTY HALL (Le Jeu des 3 Portes)",
            font=("Segoe UI", 14, "bold"),
            fg=THEME["blue"],
            bg=THEME["bg_card"]
        ).pack(side="left")

        tk.Label(
            header,
            text="🚗 1 Voiture • 🐐 2 Chèvres",
            font=("Segoe UI", 9, "bold"),
            fg=THEME["amber"],
            bg="#78350f",
            padx=10, pady=4
        ).pack(side="right")

        # 2. Notebook
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=12)

        # Onglet 1 : Jeu Interactif
        self.tab_game = tk.Frame(self.notebook, bg=THEME["bg_card"])
        self.notebook.add(self.tab_game, text="  🎮 Jouer en Direct (Pas à Pas)  ")
        self.build_tab_game()

        # Onglet 2 : Simulation Monte-Carlo
        self.tab_sim = tk.Frame(self.notebook, bg=THEME["bg_card"])
        self.notebook.add(self.tab_sim, text="  ⚡ Simulation Monte-Carlo (10 000 parties)  ")
        self.build_tab_sim()

        # Onglet 3 : Explication Mathématique
        self.tab_theory = tk.Frame(self.notebook, bg=THEME["bg_card"])
        self.notebook.add(self.tab_theory, text="  🧠 Pourquoi Changer Double les Chances ?  ")
        self.build_tab_theory()

    def build_tab_game(self):
        # Instructions en haut
        self.lbl_instruction = tk.Label(
            self.tab_game,
            text="👉 ÉTAPE 1 : Cliquez sur une porte pour faire votre choix initial.",
            font=("Segoe UI", 12, "bold"),
            fg=THEME["cyan"],
            bg=THEME["bg_card"],
            pady=8
        )
        self.lbl_instruction.pack(fill="x")

        # Zone Canvas des 3 portes
        self.canvas_doors = tk.Canvas(self.tab_game, bg="#111827", height=280, highlightthickness=1, highlightbackground=THEME["border"])
        self.canvas_doors.pack(fill="x", padx=20, pady=5)
        self.canvas_doors.bind("<Button-1>", self.on_door_click)
        self.canvas_doors.bind("<Configure>", lambda e: self.render_doors())

        # Zone de boutons de décision (Garder / Changer / Rejouer)
        self.decision_frame = tk.Frame(self.tab_game, bg=THEME["bg_card"], pady=8)
        self.decision_frame.pack(fill="x")

        self.btn_stay = tk.Button(
            self.decision_frame,
            text="🔒 GARDER MON CHOIX INITIAL",
            font=("Segoe UI", 10, "bold"),
            bg=THEME["emerald"],
            fg="#022c22",
            relief="flat",
            padx=16, pady=8,
            cursor="hand2",
            state="disabled",
            command=lambda: self.make_decision(switch=False)
        )
        self.btn_stay.pack(side="left", padx=(30, 10))

        self.btn_switch = tk.Button(
            self.decision_frame,
            text="🔄 CHANGER POUR L'AUTRE PORTE",
            font=("Segoe UI", 10, "bold"),
            bg=THEME["amber"],
            fg="#451a03",
            relief="flat",
            padx=16, pady=8,
            cursor="hand2",
            state="disabled",
            command=lambda: self.make_decision(switch=True)
        )
        self.btn_switch.pack(side="left", padx=10)

        self.btn_replay = tk.Button(
            self.decision_frame,
            text="🎲 NOUVELLE PARTIE",
            font=("Segoe UI", 10, "bold"),
            bg=THEME["bg_card_alt"],
            fg=THEME["text_primary"],
            relief="flat",
            padx=16, pady=8,
            cursor="hand2",
            command=self.reset_game
        )
        self.btn_replay.pack(side="right", padx=30)

        # Tableau des scores en direct
        score_card = tk.Frame(self.tab_game, bg="#111827", padx=16, pady=10, highlightthickness=1, highlightbackground=THEME["border"])
        score_card.pack(fill="x", padx=20, pady=(5, 10))

        tk.Label(score_card, text="📊 Vos statistiques en direct sur cette session :", font=("Segoe UI", 10, "bold"), fg=THEME["text_primary"], bg="#111827").pack(anchor="w")

        row = tk.Frame(score_card, bg="#111827")
        row.pack(fill="x", pady=(4, 0))

        self.lbl_score_total = tk.Label(row, text="Parties jouées : 0", font=("Segoe UI", 9), fg=THEME["text_secondary"], bg="#111827")
        self.lbl_score_total.pack(side="left", padx=(0, 20))

        self.lbl_score_stay = tk.Label(row, text="En Gardant : 0 victoires / 0 (0.0 %)", font=("Segoe UI", 9, "bold"), fg=THEME["emerald"], bg="#111827")
        self.lbl_score_stay.pack(side="left", padx=20)

        self.lbl_score_switch = tk.Label(row, text="En Changeant : 0 victoires / 0 (0.0 %)", font=("Segoe UI", 9, "bold"), fg=THEME["amber"], bg="#111827")
        self.lbl_score_switch.pack(side="left", padx=20)

    def render_doors(self):
        self.canvas_doors.delete("all")
        w = self.canvas_doors.winfo_width()
        h = self.canvas_doors.winfo_height()
        if w < 100 or h < 100:
            return

        door_w = min(140, (w - 120) // 3)
        door_h = min(220, h - 40)
        gap = (w - 3 * door_w) // 4
        y1 = (h - door_h) // 2
        y2 = y1 + door_h

        self.door_hitboxes = []

        for i in range(3):
            x1 = gap + i * (door_w + gap)
            x2 = x1 + door_w
            self.door_hitboxes.append((x1, y1, x2, y2, i))

            # Détermination de l'état de la porte
            is_initial = (self.game.player_initial_choice == i)
            is_host = (self.game.host_opened_door == i)
            is_final = (self.game.player_final_choice == i)
            is_car = (self.game.car_door == i)

            # Rendu visuel
            if self.game.step == "CHOICE":
                # Portes fermées
                self.draw_closed_door(x1, y1, x2, y2, i + 1, is_selected=False)
            elif self.game.step == "DECISION":
                if is_host:
                    self.draw_opened_door(x1, y1, x2, y2, i + 1, content="🐐", label="Chèvre (Ouverte par l'animateur)", bg="#78350f")
                elif is_initial:
                    self.draw_closed_door(x1, y1, x2, y2, i + 1, is_selected=True)
                else:
                    self.draw_closed_door(x1, y1, x2, y2, i + 1, is_selected=False)
            elif self.game.step == "RESULT":
                if is_car:
                    lbl = "🚗 VOITURE (Victoire !)" if is_final else "🚗 Voiture"
                    self.draw_opened_door(x1, y1, x2, y2, i + 1, content="🚗", label=lbl, bg="#065f46" if is_final else "#1e293b", highlight=is_final)
                else:
                    lbl = "🐐 Chèvre (Perdu)" if is_final else "🐐 Chèvre"
                    self.draw_opened_door(x1, y1, x2, y2, i + 1, content="🐐", label=lbl, bg="#881337" if is_final else "#1e293b", highlight=is_final)

    def draw_closed_door(self, x1, y1, x2, y2, number, is_selected=False):
        fill_c = "#3b2a1a" if not is_selected else "#0369a1"
        outline_c = THEME["cyan"] if is_selected else "#5c4033"
        lw = 3 if is_selected else 1

        self.canvas_doors.create_rectangle(x1, y1, x2, y2, fill=fill_c, outline=outline_c, width=lw)
        # Poignée
        self.canvas_doors.create_oval(x2 - 20, (y1 + y2) // 2 - 6, x2 - 8, (y1 + y2) // 2 + 6, fill="#f59e0b", outline="")
        # Numéro de porte
        self.canvas_doors.create_text((x1 + x2) // 2, y1 + 45, text=str(number), fill="#ffffff", font=("Segoe UI", 24, "bold"))
        self.canvas_doors.create_text((x1 + x2) // 2, y2 - 25, text="PORTE FERMÉE" if not is_selected else "★ VOTRE CHOIX ★", fill=THEME["cyan"] if is_selected else THEME["text_secondary"], font=("Segoe UI", 9, "bold"))

    def draw_opened_door(self, x1, y1, x2, y2, number, content="🐐", label="", bg="#1e293b", highlight=False):
        out_c = THEME["emerald"] if highlight and content == "🚗" else (THEME["rose"] if highlight else THEME["border"])
        lw = 3 if highlight else 1

        self.canvas_doors.create_rectangle(x1, y1, x2, y2, fill=bg, outline=out_c, width=lw)
        # Emoji central
        self.canvas_doors.create_text((x1 + x2) // 2, (y1 + y2) // 2 - 10, text=content, font=("Segoe UI", 36))
        # Libellé
        self.canvas_doors.create_text((x1 + x2) // 2, y2 - 20, text=label, fill="#ffffff", font=("Segoe UI", 8, "bold"))

    def on_door_click(self, event):
        if self.game.step != "CHOICE":
            return
        for x1, y1, x2, y2, idx in self.door_hitboxes:
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                self.game = mh.player_selects_door(self.game, idx)
                host_door_num = self.game.host_opened_door + 1
                init_door_num = self.game.player_initial_choice + 1
                
                # Trouver l'autre porte
                other_door_num = [d + 1 for d in range(3) if d != self.game.player_initial_choice and d != self.game.host_opened_door][0]

                self.lbl_instruction.config(
                    text=f"🐐 L'animateur ouvre la Porte {host_door_num} (Chèvre) ! Gardez-vous la Porte {init_door_num} ou changez-vous pour la Porte {other_door_num} ?",
                    fg=THEME["amber"]
                )
                self.btn_stay.config(state="normal", text=f"🔒 GARDER LA PORTE {init_door_num}")
                self.btn_switch.config(state="normal", text=f"🔄 CHANGER POUR LA PORTE {other_door_num}")
                self.render_doors()
                break

    def make_decision(self, switch: bool):
        if self.game.step != "DECISION":
            return
        self.game = mh.player_final_decision(self.game, switch)
        self.btn_stay.config(state="disabled")
        self.btn_switch.config(state="disabled")

        # Mise à jour des stats
        self.stats["total_games"] += 1
        if switch:
            self.stats["switch_total"] += 1
            if self.game.won:
                self.stats["switch_wins"] += 1
        else:
            self.stats["stay_total"] += 1
            if self.game.won:
                self.stats["stay_wins"] += 1

        self.update_score_labels()

        if self.game.won:
            self.lbl_instruction.config(
                text="🎉 GAGNÉ ! Vous repartez avec la voiture 🚗 ! Cliquez sur 'Nouvelle partie' pour rejouer.",
                fg=THEME["emerald"]
            )
        else:
            self.lbl_instruction.config(
                text="😢 PERDU ! Vous repartez avec une chèvre 🐐. Cliquez sur 'Nouvelle partie' pour réessayer !",
                fg=THEME["rose"]
            )

        self.render_doors()

    def update_score_labels(self):
        st = self.stats
        self.lbl_score_total.config(text=f"Parties jouées : {st['total_games']}")

        rate_stay = (st['stay_wins'] / st['stay_total'] * 100) if st['stay_total'] else 0
        self.lbl_score_stay.config(text=f"En Gardant : {st['stay_wins']} vict. / {st['stay_total']} ({rate_stay:.1f} %)")

        rate_switch = (st['switch_wins'] / st['switch_total'] * 100) if st['switch_total'] else 0
        self.lbl_score_switch.config(text=f"En Changeant : {st['switch_wins']} vict. / {st['switch_total']} ({rate_switch:.1f} %)")

    def reset_game(self):
        self.game = mh.start_new_game(3)
        self.btn_stay.config(state="disabled", text="🔒 GARDER MON CHOIX")
        self.btn_switch.config(state="disabled", text="🔄 CHANGER DE PORTE")
        self.lbl_instruction.config(
            text="👉 ÉTAPE 1 : Cliquez sur une porte pour faire votre choix initial.",
            fg=THEME["cyan"]
        )
        self.render_doors()

    # -------------------------------------------------------------
    # SIMULATION MONTE-CARLO
    # -------------------------------------------------------------
    def build_tab_sim(self):
        ctrl = tk.Frame(self.tab_sim, bg=THEME["bg_card_alt"], padx=16, pady=10)
        ctrl.pack(fill="x", padx=15, pady=10)

        tk.Label(ctrl, text="Comparaison expérimentale des stratégies sur des milliers de parties", font=("Segoe UI", 10, "bold"), fg=THEME["text_primary"], bg=THEME["bg_card_alt"]).pack(anchor="w")

        btn_row = tk.Frame(ctrl, bg=THEME["bg_card_alt"])
        btn_row.pack(anchor="w", pady=(6, 0))

        self.mc_trials_var = tk.IntVar(value=10000)
        for tr in [1000, 5000, 10000, 50000]:
            tk.Radiobutton(btn_row, text=f"{tr:,} parties", variable=self.mc_trials_var, value=tr, bg=THEME["bg_card_alt"], fg=THEME["text_primary"], selectcolor=THEME["bg_main"], font=("Segoe UI", 9)).pack(side="left", padx=5)

        btn_run = tk.Button(btn_row, text="⚡ LANCER LA SIMULATION", font=("Segoe UI", 9, "bold"), bg=THEME["blue"], fg="#ffffff", relief="flat", padx=14, pady=4, cursor="hand2", command=self.run_simulation)
        btn_run.pack(side="left", padx=15)

        self.sim_results_frame = tk.Frame(self.tab_sim, bg=THEME["bg_card"], padx=15, pady=10)
        self.sim_results_frame.pack(fill="both", expand=True, padx=15, pady=5)

        # Lancer automatiquement une simulation 10 000 parties par défaut
        self.after(200, self.run_simulation)

    def run_simulation(self):
        trials = self.mc_trials_var.get()
        res = mh.simulate_monty_hall(trials)

        for child in self.sim_results_frame.winfo_children():
            child.destroy()

        tk.Label(
            self.sim_results_frame,
            text=f"📊 Résultats de la simulation Monte-Carlo ({trials:,} parties indépendantes) :",
            font=("Segoe UI", 11, "bold"),
            fg=THEME["cyan"],
            bg=THEME["bg_card"]
        ).pack(anchor="w", pady=(0, 10))

        card = tk.Frame(self.sim_results_frame, bg="#111827", padx=16, pady=14, highlightthickness=1, highlightbackground=THEME["border"])
        card.pack(fill="x")

        # Stratégie Garder
        r1 = tk.Frame(card, bg="#111827")
        r1.pack(fill="x", pady=4)
        tk.Label(r1, text="🔒 Stratégie 'Toujours Garder' :", font=("Segoe UI", 11, "bold"), fg=THEME["emerald"], bg="#111827", width=30, anchor="w").pack(side="left")
        tk.Label(r1, text=f"{res['stay_rate']*100:6.2f} % de victoires ({res['stay_wins']:,} victoires)", font=("Segoe UI", 11, "bold"), fg="#ffffff", bg="#111827").pack(side="left", padx=10)
        tk.Label(r1, text=f"|  Théorie : {res['theory_stay']*100:.2f} % (1/3)", font=("Segoe UI", 10), fg=THEME["text_secondary"], bg="#111827").pack(side="left", padx=10)

        # Stratégie Changer
        r2 = tk.Frame(card, bg="#111827")
        r2.pack(fill="x", pady=4)
        tk.Label(r2, text="🔄 Stratégie 'Toujours Changer' :", font=("Segoe UI", 11, "bold"), fg=THEME["amber"], bg="#111827", width=30, anchor="w").pack(side="left")
        tk.Label(r2, text=f"{res['switch_rate']*100:6.2f} % de victoires ({res['switch_wins']:,} victoires)", font=("Segoe UI", 11, "bold"), fg="#ffffff", bg="#111827").pack(side="left", padx=10)
        tk.Label(r2, text=f"|  Théorie : {res['theory_switch']*100:.2f} % (2/3)", font=("Segoe UI", 10), fg=THEME["text_secondary"], bg="#111827").pack(side="left", padx=10)

        # Verdict
        tk.Frame(card, height=1, bg=THEME["border"]).pack(fill="x", pady=10)
        tk.Label(
            card,
            text=f"🔥 Conclusion : Changer de porte DOUBLE exactement vos chances de gagner (66.7 % contre 33.3 %) !",
            font=("Segoe UI", 11, "bold"),
            fg=THEME["cyan"],
            bg="#111827"
        ).pack(anchor="w")

    # -------------------------------------------------------------
    # THÉORIE & EXPLICATION
    # -------------------------------------------------------------
    def build_tab_theory(self):
        container = tk.Frame(self.tab_theory, bg=THEME["bg_card"], padx=20, pady=15)
        container.pack(fill="both", expand=True)

        txt = (
            "🧐 Pourquoi notre intuition nous trompe-t-elle ?\n\n"
            "1. Au départ (votre 1er choix) :\n"
            "   • Vous avez 1 chance sur 3 (33.3 %) de choisir la voiture.\n"
            "   • Vous avez 2 chances sur 3 (66.7 %) de choisir une chèvre.\n\n"
            "2. L'action de l'animateur (qui sait où est la voiture) :\n"
            "   • L'animateur N'OUVRE PAS une porte au hasard : il élimine volontairement une chèvre parmi les portes restantes.\n"
            "   • Si votre 1er choix était une chèvre (ce qui arrive 2 fois sur 3 !), l'animateur est OBLIGÉ d'ouvrir la seule autre chèvre.\n"
            "   • La voiture se retrouve donc TOUJOURS derrière la dernière porte restante !\n\n"
            "3. En résumé :\n"
            "   • Si vous GARDEZ votre porte, vous ne gagnez que si votre 1er choix était bon -> 1/3 (33.3 %).\n"
            "   • Si vous CHANGEZ de porte, vous gagnez chaque fois que votre 1er choix était mauvais -> 2/3 (66.7 %) !\n\n"
            "💡 Astuce pour s'en convaincre : Imaginez le même jeu avec 100 portes et 99 chèvres !\n"
            "Vous choisissez 1 porte (1 % de chance). L'animateur ouvre ensuite 98 portes pleines de chèvres.\n"
            "Il ne reste que votre porte et une autre... Changez-vous ?"
        )

        tk.Label(
            container,
            text=txt,
            font=("Segoe UI", 10),
            fg=THEME["text_primary"],
            bg=THEME["bg_card"],
            justify="left"
        ).pack(anchor="w")
