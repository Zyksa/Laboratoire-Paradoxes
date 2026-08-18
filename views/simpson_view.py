"""
views/simpson_view.py
Vue interactive pour le Paradoxe de Simpson.
Illustre comment une variable confondante peut inverser la conclusion statistique
entre des sous-groupes séparés et la population totale réunie.
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable

from theme import THEME
import core.simpson as sp


class SimpsonView(tk.Frame):
    """Vue interactive pour le Paradoxe de Simpson."""
    def __init__(self, parent, on_back_to_hub: Optional[Callable] = None):
        super().__init__(parent, bg=THEME["bg_main"])
        self.on_back_to_hub = on_back_to_hub

        self.build_ui()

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
                activebackground=THEME["rose"],
                activeforeground="#ffffff",
                relief="flat",
                padx=10, pady=4,
                cursor="hand2",
                command=self.on_back_to_hub
            )
            btn_back.pack(side="left", padx=(0, 15))

        tk.Label(
            header,
            text="📊 LE PARADOXE DE SIMPSON (L'Inversion Statistique)",
            font=("Segoe UI", 14, "bold"),
            fg=THEME["rose"],
            bg=THEME["bg_card"]
        ).pack(side="left")

        tk.Label(
            header,
            text="⚠️ Variables confondantes & Biais de pondération",
            font=("Segoe UI", 9, "bold"),
            fg=THEME["amber"],
            bg="#78350f",
            padx=10, pady=4
        ).pack(side="right")

        # 2. Contenu
        content = tk.Frame(self, bg=THEME["bg_card"], padx=20, pady=15)
        content.pack(fill="both", expand=True, padx=20, pady=12)

        data = sp.get_classic_simpson_example()
        g1, g2 = data["subgroups"]

        tk.Label(
            content,
            text="Exemple Clinique : Comparaison de deux traitements médicaux A et B",
            font=("Segoe UI", 12, "bold"),
            fg=THEME["text_primary"],
            bg=THEME["bg_card"]
        ).pack(anchor="w", pady=(0, 10))

        # Tableau visuel
        table_card = tk.Frame(content, bg="#111827", padx=16, pady=12, highlightthickness=1, highlightbackground=THEME["border"])
        table_card.pack(fill="x")

        # Ligne 1 : Cas Légers
        self.create_row(
            table_card,
            title="1. Patients Cas Légers :",
            stat_a=f"{g1.treat_a_success}/{g1.treat_a_total} guéris ({g1.treat_a_rate*100:.1f} %)",
            stat_b=f"{g1.treat_b_success}/{g1.treat_b_total} guéris ({g1.treat_b_rate*100:.1f} %)",
            winner="🏆 Vainqueur : Traitement A",
            winner_color=THEME["cyan"]
        )

        tk.Frame(table_card, height=1, bg=THEME["border"]).pack(fill="x", pady=6)

        # Ligne 2 : Cas Graves
        self.create_row(
            table_card,
            title="2. Patients Cas Graves :",
            stat_a=f"{g2.treat_a_success}/{g2.treat_a_total} guéris ({g2.treat_a_rate*100:.1f} %)",
            stat_b=f"{g2.treat_b_success}/{g2.treat_b_total} guéris ({g2.treat_b_rate*100:.1f} %)",
            winner="🏆 Vainqueur : Traitement A",
            winner_color=THEME["cyan"]
        )

        tk.Frame(table_card, height=2, bg=THEME["amber"]).pack(fill="x", pady=8)

        # Ligne 3 : Total Combiné
        self.create_row(
            table_card,
            title="3. TOTAL GLOBAL (Tous patients réunis) :",
            stat_a=f"{data['total_a_success']}/{data['total_a_total']} guéris ({data['rate_a']*100:.1f} %)",
            stat_b=f"{data['total_b_success']}/{data['total_b_total']} guéris ({data['rate_b']*100:.1f} %)",
            winner="💥 Vainqueur global : Traitement B !?",
            winner_color=THEME["rose"]
        )

        # Explication
        exp_card = tk.Frame(content, bg="#111827", padx=16, pady=12, highlightthickness=1, highlightbackground=THEME["border"])
        exp_card.pack(fill="both", expand=True, pady=(15, 0))

        tk.Label(exp_card, text="🧠 Comment est-ce mathématiquement possible ?", font=("Segoe UI", 10, "bold"), fg=THEME["cyan"], bg="#111827").pack(anchor="w")

        exp_text = (
            "• Le Traitement A est MEILLEUR chez les cas légers (93.1 % vs 86.7 %).\n"
            "• Le Traitement A est AUSSI MEILLEUR chez les cas graves (73.0 % vs 68.8 %).\n"
            "• Et pourtant, le Traitement B semble meilleur globalement (82.6 % vs 78.0 %) !\n\n"
            "🔍 La Raison (Biais de répartition) :\n"
            "Le Traitement A a été donné en très grande majorité aux patients GRAVES (263 cas graves sur 350, soit 75 % du groupe A).\n"
            "À l'inverse, le Traitement B a été donné en très grande majorité aux patients LÉGERS (270 cas légers sur 350, soit 77 % du groupe B).\n\n"
            "Comme les cas graves ont naturellement un taux de guérison plus bas, le Traitement A est 'plombé' par la sévérité de ses patients.\n"
            "🎯 Leçon : Ne jamais agréger aveuglément des données sans vérifier les variables cachées !"
        )
        tk.Label(exp_card, text=exp_text, font=("Consolas", 9), fg=THEME["text_primary"], bg="#111827", justify="left").pack(anchor="w", pady=(4, 0))

    def create_row(self, parent, title, stat_a, stat_b, winner, winner_color):
        row = tk.Frame(parent, bg="#111827")
        row.pack(fill="x", pady=4)

        tk.Label(row, text=title, font=("Segoe UI", 10, "bold"), fg=THEME["text_primary"], bg="#111827", width=34, anchor="w").pack(side="left")
        tk.Label(row, text=f"Traitement A : {stat_a}", font=("Segoe UI", 9), fg=THEME["cyan"], bg="#111827", width=28, anchor="w").pack(side="left")
        tk.Label(row, text=f"Traitement B : {stat_b}", font=("Segoe UI", 9), fg=THEME["amber"], bg="#111827", width=28, anchor="w").pack(side="left")
        tk.Label(row, text=winner, font=("Segoe UI", 10, "bold"), fg=winner_color, bg="#111827").pack(side="left", padx=10)
