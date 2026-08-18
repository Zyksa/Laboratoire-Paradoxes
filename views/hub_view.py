"""
views/hub_view.py
Écran d'accueil principal (Hub des Paradoxes).
Présente les différents paradoxes sous forme de cartes modernes interactives
permettant à l'utilisateur de choisir et lancer l'expérience souhaitée.
"""

import tkinter as tk
from tkinter import ttk
from typing import Callable

from theme import THEME, enable_mousewheel_scroll


PARADOXES_CATALOG = [
    {
        "id": "birthday",
        "icon": "🎂",
        "title": "Paradoxe des Anniversaires",
        "subtitle": "Paires, Triplets & Aléatoire Parfait CSPRNG",
        "category": "Combinatoire & Probabilités",
        "color": THEME["cyan"],
        "badge_bg": "#083344",
        "description": (
            "Pourquoi suffit-il de seulement 23 personnes pour avoir plus de 50 % de chance "
            "que deux d'entre elles partagent le même anniversaire ?\n"
            "• Analyse des groupes (25, 50, 70, 100, 200, 400)\n"
            "• Mise en avant des paires et triplets remarquables\n"
            "• Heatmap 365 jours & Simulation Monte-Carlo"
        )
    },
    {
        "id": "monty_hall",
        "icon": "🚪",
        "title": "Paradoxe de Monty Hall",
        "subtitle": "Le Jeu Télévisé des 3 Portes (Voiture vs Chèvres)",
        "category": "Probabilités Conditionnelles",
        "color": THEME["blue"],
        "badge_bg": "#1e3a8a",
        "description": (
            "Une voiture est cachée derrière 3 portes. Après avoir éliminé une chèvre, l'animateur vous propose de changer.\n"
            "• Mode jeu interactif pas à pas avec portes animées\n"
            "• Démonstration que changer DOUBLE vos chances de gagner (66.7 %)\n"
            "• Simulation Monte-Carlo de 10 000 parties"
        )
    },
    {
        "id": "benford",
        "icon": "🔢",
        "title": "La Loi de Benford",
        "subtitle": "Le Mystère du Premier Chiffre & Détection de Fraude",
        "category": "Statistiques & Audit Financier",
        "color": THEME["amber"],
        "badge_bg": "#78350f",
        "description": (
            "Dans les données réelles (populations, bourses, factures), le chiffre 1 commence 30.1 % des nombres !\n"
            "• Test sur Fibonacci, puissances de 2 et villes\n"
            "• Comparaison graphique à la courbe logarithmique log10(1+1/d)\n"
            "• Test du Chi-carré pour démasquer les faux chiffres"
        )
    },
    {
        "id": "two_children",
        "icon": "👶",
        "title": "Paradoxe des Deux Enfants",
        "subtitle": "L'Impact Contre-Intuitif de l'Information Supplémentaire",
        "category": "Probabilités Bayésiennes",
        "color": THEME["purple"],
        "badge_bg": "#4c1d95",
        "description": (
            "Sachant qu'une famille a au moins un garçon, quelle est la chance qu'elle en ait deux ?\n"
            "• Pourquoi la réponse passe de 33.3 % à 50 % selon la formulation\n"
            "• L'incroyable énigme du 'garçon né un mardi' (48.15 %)\n"
            "• Simulation en direct de 50 000 familles"
        )
    },
    {
        "id": "simpson",
        "icon": "📊",
        "title": "Paradoxe de Simpson",
        "subtitle": "L'Inversion de Tendance Statistique",
        "category": "Biais d'Échantillonnage",
        "color": THEME["rose"],
        "badge_bg": "#881337",
        "description": (
            "Un traitement médical peut être meilleur dans chaque sous-groupe séparé, mais sembler pire au global !\n"
            "• Étude de cas clinique interactive (cas bénins vs graves)\n"
            "• Explication du piège des variables confondantes\n"
            "• Visualisation de l'effet de pondération"
        )
    },
]


class HubView(tk.Frame):
    """Écran d'accueil principal du laboratoire de paradoxes."""
    def __init__(self, parent, on_select_paradox: Callable[[str], None]):
        super().__init__(parent, bg=THEME["bg_main"])
        self.on_select_paradox = on_select_paradox

        self.build_ui()

    def build_ui(self):
        # 1. Bannière supérieure
        banner = tk.Frame(self, bg=THEME["bg_card"], padx=25, pady=16, highlightthickness=1, highlightbackground=THEME["border"])
        banner.pack(fill="x")

        tk.Label(
            banner,
            text="🔮 LABORATOIRE DES PARADOXES MATHÉMATIQUES",
            font=("Segoe UI", 16, "bold"),
            fg=THEME["cyan"],
            bg=THEME["bg_card"]
        ).pack(anchor="w")

        tk.Label(
            banner,
            text="Sélectionnez un paradoxe pour lancer son simulateur interactif et comprendre pourquoi notre intuition nous trompe.",
            font=("Segoe UI", 10),
            fg=THEME["text_secondary"],
            bg=THEME["bg_card"]
        ).pack(anchor="w", pady=(3, 0))

        # 2. Zone défilable pour la grille de cartes
        container = tk.Frame(self, bg=THEME["bg_main"])
        container.pack(fill="both", expand=True, padx=20, pady=15)

        self.canvas_hub = tk.Canvas(container, bg=THEME["bg_main"], highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.canvas_hub.yview)

        self.scroll_frame = tk.Frame(self.canvas_hub, bg=THEME["bg_main"])
        self.scroll_frame.bind("<Configure>", lambda e: self.canvas_hub.configure(scrollregion=self.canvas_hub.bbox("all")))

        self.canvas_window = self.canvas_hub.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        self.canvas_hub.configure(yscrollcommand=self.scrollbar.set)

        self.canvas_hub.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        self.canvas_hub.bind("<Configure>", lambda e: self.canvas_hub.itemconfig(self.canvas_window, width=e.width))

        # Activation du défilement à la molette sur le hub
        enable_mousewheel_scroll(self.canvas_hub, self)

        # Génération des cartes de paradoxes
        for p in PARADOXES_CATALOG:
            self.create_paradox_card(p)

    def create_paradox_card(self, p: dict):
        card = tk.Frame(
            self.scroll_frame,
            bg=THEME["bg_card"],
            padx=18, pady=14,
            highlightthickness=1,
            highlightbackground=p["color"]
        )
        card.pack(fill="x", pady=6, padx=4)

        # En-tête de carte
        head = tk.Frame(card, bg=THEME["bg_card"])
        head.pack(fill="x")

        # Icône + Titre
        tk.Label(head, text=p["icon"], font=("Segoe UI", 20), bg=THEME["bg_card"]).pack(side="left", padx=(0, 10))

        title_box = tk.Frame(head, bg=THEME["bg_card"])
        title_box.pack(side="left")

        tk.Label(title_box, text=p["title"], font=("Segoe UI", 12, "bold"), fg=p["color"], bg=THEME["bg_card"]).pack(anchor="w")
        tk.Label(title_box, text=p["subtitle"], font=("Segoe UI", 9), fg=THEME["text_secondary"], bg=THEME["bg_card"]).pack(anchor="w")

        # Badge catégorie
        tk.Label(
            head,
            text=p["category"],
            font=("Segoe UI", 8, "bold"),
            fg=p["color"],
            bg=p["badge_bg"],
            padx=8, pady=3
        ).pack(side="right", padx=(10, 0))

        # Séparateur
        tk.Frame(card, height=1, bg=THEME["border"]).pack(fill="x", pady=8)

        # Corps avec description et bouton
        body = tk.Frame(card, bg=THEME["bg_card"])
        body.pack(fill="x")

        tk.Label(
            body,
            text=p["description"],
            font=("Segoe UI", 9),
            fg=THEME["text_primary"],
            bg=THEME["bg_card"],
            justify="left"
        ).pack(side="left", fill="x", expand=True)

        btn_launch = tk.Button(
            body,
            text="🚀 EXPLORER",
            font=("Segoe UI", 10, "bold"),
            bg=p["color"],
            fg="#042f2e" if p["color"] == THEME["cyan"] else "#ffffff",
            activebackground=THEME["bg_card_alt"],
            relief="flat",
            padx=16, pady=8,
            cursor="hand2",
            command=lambda pid=p["id"]: self.on_select_paradox(pid)
        )
        btn_launch.pack(side="right", padx=(15, 0))
