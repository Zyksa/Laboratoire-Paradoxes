"""
views/two_children_view.py
Vue interactive pour le Paradoxe des Deux Enfants.
Explore l'impact de l'information supplémentaire (au moins un garçon, l'aîné est un garçon, garçon né un mardi)
sur la probabilité conditionnelle que les deux enfants soient des garçons.
"""

import threading
import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable, Dict

from theme import THEME
import core.two_children as tc


class TwoChildrenView(tk.Frame):
    """Vue interactive pour le Paradoxe des Deux Enfants."""
    def __init__(self, parent, on_back_to_hub: Optional[Callable] = None):
        super().__init__(parent, bg=THEME["bg_main"])
        self.on_back_to_hub = on_back_to_hub

        self.build_ui()
        self.run_simulation()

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
                activebackground=THEME["purple"],
                activeforeground="#ffffff",
                relief="flat",
                padx=10, pady=4,
                cursor="hand2",
                command=self.on_back_to_hub
            )
            btn_back.pack(side="left", padx=(0, 15))

        tk.Label(
            header,
            text="👶 LE PARADOXE DES DEUX ENFANTS (Probabilités Conditionnelles)",
            font=("Segoe UI", 14, "bold"),
            fg=THEME["purple"],
            bg=THEME["bg_card"]
        ).pack(side="left")

        tk.Label(
            header,
            text="🎲 L'impact surprenant de l'information",
            font=("Segoe UI", 9, "bold"),
            fg=THEME["cyan"],
            bg="#083344",
            padx=10, pady=4
        ).pack(side="right")

        # 2. Contenu principal
        content = tk.Frame(self, bg=THEME["bg_card"], padx=20, pady=15)
        content.pack(fill="both", expand=True, padx=20, pady=12)

        # Bouton relancer simulation
        top_row = tk.Frame(content, bg=THEME["bg_card"])
        top_row.pack(fill="x", pady=(0, 10))

        tk.Label(top_row, text="Comparaison des 3 énigmes classiques sur un échantillon de 50 000 familles :", font=("Segoe UI", 11, "bold"), fg=THEME["text_primary"], bg=THEME["bg_card"]).pack(side="left")
        self.btn_sim = tk.Button(top_row, text="⚡ Relancer 50 000 familles", font=("Segoe UI", 9, "bold"), bg=THEME["purple"], fg="#ffffff", relief="flat", padx=12, pady=4, cursor="hand2", command=self.run_simulation)
        self.btn_sim.pack(side="right")

        # 3 Cartes de scénarios
        self.cards_container = tk.Frame(content, bg=THEME["bg_card"])
        self.cards_container.pack(fill="x", pady=6)
        self.cards_container.columnconfigure((0, 1, 2), weight=1, uniform="scenarios")

        # Scénario 1
        self.card1, self.lbl1_emp, self.lbl1_th = self.create_scenario_card(
            self.cards_container, 0,
            title="1. 'Au moins un garçon'",
            cond_desc="Vous apprenez qu'au moins l'un des enfants est un garçon.",
            question="Quelle est la probabilité que les deux soient des garçons ?",
            theory_text="1 / 3 = 33.33 %",
            color=THEME["cyan"]
        )

        # Scénario 2
        self.card2, self.lbl2_emp, self.lbl2_th = self.create_scenario_card(
            self.cards_container, 1,
            title="2. 'L'aîné est un garçon'",
            cond_desc="Vous apprenez que le premier enfant né est un garçon.",
            question="Quelle est la probabilité que les deux soient des garçons ?",
            theory_text="1 / 2 = 50.00 %",
            color=THEME["emerald"]
        )

        # Scénario 3
        self.card3, self.lbl3_emp, self.lbl3_th = self.create_scenario_card(
            self.cards_container, 2,
            title="3. 'Un garçon né un Mardi'",
            cond_desc="Vous apprenez que l'un est un garçon né un Mardi.",
            question="Quelle est la probabilité que les deux soient des garçons ?",
            theory_text="13 / 27 ≈ 48.15 %",
            color=THEME["amber"]
        )

        # Explications détaillées en bas
        explain_box = tk.Frame(content, bg="#111827", padx=16, pady=12, highlightthickness=1, highlightbackground=THEME["border"])
        explain_box.pack(fill="both", expand=True, pady=(15, 0))

        tk.Label(explain_box, text="🧠 Pourquoi les résultats changent-ils autant ?", font=("Segoe UI", 10, "bold"), fg=THEME["cyan"], bg="#111827").pack(anchor="w")

        exp_txt = (
            "• Les 4 familles possibles au départ : (G, G), (G, F), (F, G), (F, F) avec probabilité 1/4 chacune.\n\n"
            "• Cas 1 ('Au moins un garçon') : On élimine uniquement (F, F). Il reste 3 cas possibles {(G,G), (G,F), (F,G)} dont un seul avec 2 garçons -> 1/3 (33.3 %).\n"
            "• Cas 2 ('L'aîné est un garçon') : On élimine (F, G) et (F, F). Il reste {(G,G), (G,F)} -> 1/2 (50.0 %).\n"
            "• Cas 3 ('Garçon né un mardi' - Énigme de Foshee) : Le fait de spécifier le jour de naissance brise la symétrie ! Sur les 196 combinaisons possibles (sexe + jour),\n"
            "  il y a 27 combinaisons contenant au moins un garçon né un mardi, et 13 d'entre elles comportent 2 garçons -> 13/27 ≈ 48.15 % !"
        )
        tk.Label(explain_box, text=exp_txt, font=("Consolas", 9), fg=THEME["text_primary"], bg="#111827", justify="left").pack(anchor="w", pady=(4, 0))

    def create_scenario_card(self, parent, col_idx, title, cond_desc, question, theory_text, color):
        card = tk.Frame(parent, bg="#111827", padx=14, pady=12, highlightthickness=2, highlightbackground=color)
        card.grid(row=0, column=col_idx, padx=6, sticky="nsew")

        tk.Label(card, text=title, font=("Segoe UI", 11, "bold"), fg=color, bg="#111827").pack(anchor="w")
        tk.Label(card, text=cond_desc, font=("Segoe UI", 8), fg=THEME["text_secondary"], bg="#111827", wraplength=220, justify="left").pack(anchor="w", pady=(2, 6))

        tk.Label(card, text=f"Théorie : {theory_text}", font=("Segoe UI", 10, "bold"), fg="#ffffff", bg="#111827").pack(anchor="w")
        lbl_emp = tk.Label(card, text="Empirique : calcul...", font=("Segoe UI", 11, "bold"), fg=color, bg="#111827")
        lbl_emp.pack(anchor="w", pady=(2, 0))

        lbl_th = tk.Label(card, text="", font=("Segoe UI", 8), fg=THEME["text_muted"], bg="#111827")
        lbl_th.pack(anchor="w")

        return card, lbl_emp, lbl_th

    def run_simulation(self):
        res = tc.simulate_two_children_paradox(50000)

        # Scénario 1
        p1 = res["s1_rate"] * 100
        self.lbl1_emp.config(text=f"Empirique : {p1:.2f} %")
        self.lbl1_th.config(text=f"({res['s1_two_boys']:,} / {res['s1_total']:,} familles)")

        # Scénario 2
        p2 = res["s2_rate"] * 100
        self.lbl2_emp.config(text=f"Empirique : {p2:.2f} %")
        self.lbl2_th.config(text=f"({res['s2_two_boys']:,} / {res['s2_total']:,} familles)")

        # Scénario 3
        p3 = res["s3_rate"] * 100
        self.lbl3_emp.config(text=f"Empirique : {p3:.2f} %")
        self.lbl3_th.config(text=f"({res['s3_two_boys']:,} / {res['s3_total']:,} familles)")
