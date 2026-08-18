"""
main.py
Point d'entrée principal du Laboratoire des Paradoxes Mathématiques.
Gère la navigation entre le Hub d'accueil et les simulateurs interactifs :
1. Paradoxe des Anniversaires (Paires & Triplets)
2. Paradoxe de Monty Hall (Le jeu des 3 portes)
3. La Loi de Benford (Loi du premier chiffre & détection de fraude)
4. Paradoxe des Deux Enfants (Probabilités conditionnelles)
5. Paradoxe de Simpson (Inversion de tendance statistique)
"""

import sys
import tkinter as tk
from tkinter import ttk

# Support High-DPI sur Windows pour un affichage net
try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

from theme import THEME, apply_global_ttk_styles
from views.hub_view import HubView
from views.birthday_view import BirthdayParadoxView
from views.monty_hall_view import MontyHallView
from views.benford_view import BenfordView
from views.two_children_view import TwoChildrenView
from views.simpson_view import SimpsonView


class ParadoxApp(tk.Tk):
    """Fenêtre racine et routeur principal de l'application."""
    def __init__(self):
        super().__init__()

        self.title("Laboratoire des Paradoxes Mathématiques - Simulateurs Interactifs")
        self.geometry("1280x860")
        self.minsize(1050, 700)
        self.configure(bg=THEME["bg_main"])

        # Appliquer les styles graphiques TTK unifiés
        apply_global_ttk_styles(self)

        # Conteneur principal pour basculer dynamiquement entre les vues
        self.container = tk.Frame(self, bg=THEME["bg_main"])
        self.container.pack(fill="both", expand=True)

        self.current_view = None

        # Afficher le Hub de sélection au démarrage
        self.show_hub()

    def show_hub(self):
        """Affiche le menu d'accueil Hub avec la sélection des paradoxes."""
        if self.current_view:
            self.current_view.destroy()

        self.current_view = HubView(
            self.container,
            on_select_paradox=self.launch_paradox
        )
        self.current_view.pack(fill="both", expand=True)

    def launch_paradox(self, paradox_id: str):
        """Bascule vers la vue du paradoxe sélectionné."""
        if self.current_view:
            self.current_view.destroy()

        if paradox_id == "birthday":
            self.current_view = BirthdayParadoxView(self.container, on_back_to_hub=self.show_hub)
        elif paradox_id == "monty_hall":
            self.current_view = MontyHallView(self.container, on_back_to_hub=self.show_hub)
        elif paradox_id == "benford":
            self.current_view = BenfordView(self.container, on_back_to_hub=self.show_hub)
        elif paradox_id == "two_children":
            self.current_view = TwoChildrenView(self.container, on_back_to_hub=self.show_hub)
        elif paradox_id == "simpson":
            self.current_view = SimpsonView(self.container, on_back_to_hub=self.show_hub)
        else:
            self.show_hub()
            return

        self.current_view.pack(fill="both", expand=True)


def main():
    app = ParadoxApp()
    app.mainloop()


if __name__ == "__main__":
    main()
