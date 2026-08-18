"""
theme.py
Design System et constantes de style pour la suite de simulateurs de paradoxes.
Fournit la palette graphique sombre moderne, les polices et l'utilitaire de défilement fluide.
"""

import sys
import tkinter as tk
from tkinter import ttk

# Palette moderne Dark Slate / Néon Accents
THEME = {
    "bg_main": "#0f172a",        # Slate 900 (Fond d'écran principal)
    "bg_card": "#1e293b",        # Slate 800 (Fond de carte)
    "bg_card_alt": "#334155",    # Slate 700 (Fond secondaire / survol)
    "bg_input": "#0b1329",       # Fond de champ de saisie
    "border": "#334155",         # Bordure subtile
    "border_highlight": "#475569",
    "text_primary": "#f8fafc",   # Blanc Slate pour titres et textes majeurs
    "text_secondary": "#94a3b8", # Gris clair pour libellés et descriptions
    "text_muted": "#64748b",     # Gris foncé pour métadonnées
    
    # Couleurs d'accentuation thématiques
    "cyan": "#06b6d4",           # Paradoxe des Anniversaires (Paires)
    "cyan_hover": "#0891b2",
    "emerald": "#10b981",        # Succès / Résultats positifs / Monty Hall Garder
    "emerald_hover": "#059669",
    "amber": "#f59e0b",          # Triplets / Avertissement / Benford
    "amber_hover": "#d97706",
    "rose": "#ef4444",           # Erreur / Quadruplets / Monty Hall Chèvres
    "rose_hover": "#dc2626",
    "purple": "#8b5cf6",         # Paradoxe des Deux Enfants
    "purple_hover": "#7c3aed",
    "blue": "#3b82f6",           # Paradoxe de Monty Hall / Simpson
    "blue_hover": "#2563eb",
}


def apply_global_ttk_styles(root: tk.Tk):
    """Configure les styles des widgets TTK (Notebook, Treeview, Scrollbars, Progressbar)."""
    style = ttk.Style(root)
    style.theme_use("clam")

    # Onglets (TNotebook)
    style.configure("TNotebook", background=THEME["bg_main"], borderwidth=0)
    style.configure(
        "TNotebook.Tab",
        background=THEME["bg_card"],
        foreground=THEME["text_secondary"],
        padding=[14, 7],
        font=("Segoe UI", 10, "bold")
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", THEME["bg_card_alt"])],
        foreground=[("selected", THEME["cyan"])],
    )

    # Tableaux (Treeview)
    style.configure(
        "Treeview",
        background=THEME["bg_card"],
        foreground=THEME["text_primary"],
        fieldbackground=THEME["bg_card"],
        rowheight=26,
        font=("Segoe UI", 9)
    )
    style.configure(
        "Treeview.Heading",
        background=THEME["bg_card_alt"],
        foreground=THEME["cyan"],
        font=("Segoe UI", 9, "bold"),
        relief="flat"
    )
    style.map("Treeview", background=[("selected", "#0369a1")])

    # Barre de progression
    style.configure(
        "Custom.Horizontal.TProgressbar",
        troughcolor=THEME["bg_card"],
        background=THEME["cyan"],
        thickness=10
    )


def enable_mousewheel_scroll(canvas: tk.Canvas, trigger_widget: tk.Widget = None):
    """
    Active le défilement fluide à la molette de la souris ou au touchpad
    sans obliger l'utilisateur à faire glisser manuellement la barre à droite.
    Fonctionne de manière transparente sous Windows, macOS et Linux.
    """
    def _on_mousewheel(event):
        if not canvas.winfo_exists():
            return
        if sys.platform == "darwin":
            delta = -1 * event.delta
        elif sys.platform == "win32":
            delta = -1 * (event.delta // 120)
        else:  # Linux (X11)
            delta = -1 if event.num == 4 else 1
        canvas.yview_scroll(int(delta * 2), "units")

    def _bind(event=None):
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        canvas.bind_all("<Button-4>", _on_mousewheel)
        canvas.bind_all("<Button-5>", _on_mousewheel)

    def _unbind(event=None):
        canvas.unbind_all("<MouseWheel>")
        canvas.unbind_all("<Button-4>")
        canvas.unbind_all("<Button-5>")

    widgets = [canvas]
    if trigger_widget:
        widgets.append(trigger_widget)

    for w in widgets:
        w.bind("<Enter>", _bind, add="+")
        w.bind("<Leave>", _unbind, add="+")
