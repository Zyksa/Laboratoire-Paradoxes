"""
views/benford_view.py
Vue interactive pour la Loi de Benford (Loi du Premier Chiffre).
Permet de tester différents jeux de données mathématiques, financiers et naturels
et d'analyser la conformité au test du Chi-carré (détection de fraude).
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable, Dict, List

from theme import THEME, enable_mousewheel_scroll
import core.benford as bf


class BenfordCanvasChart(tk.Canvas):
    """Histogramme comparatif entre la distribution observée et la courbe théorique de Benford."""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg="#111827", highlightthickness=1, highlightbackground=THEME["border"], **kwargs)
        self.analysis_data = {}
        self.bind("<Configure>", lambda e: self.redraw())

    def set_data(self, analysis: Dict):
        self.analysis_data = analysis
        self.redraw()

    def redraw(self):
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 100 or h < 100:
            return

        margin_left, margin_right = 60, 30
        margin_top, margin_bottom = 35, 45
        plot_w = w - margin_left - margin_right
        plot_h = h - margin_top - margin_bottom

        max_pct = 0.35  # Échelle jusqu'à 35%

        # Grille horizontale
        for p_val in [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35]:
            y = margin_top + plot_h * (1.0 - p_val / max_pct)
            self.create_line(margin_left, y, margin_left + plot_w, y, fill=THEME["border"], dash=(2, 4))
            self.create_text(margin_left - 10, y, text=f"{int(p_val * 100)}%", fill=THEME["text_secondary"], anchor="e", font=("Segoe UI", 9))

        if not self.analysis_data:
            return

        freqs = self.analysis_data.get("frequencies", {})
        theory = self.analysis_data.get("theory", {})
        is_conf = self.analysis_data.get("is_conforming", True)

        bar_color = THEME["cyan"] if is_conf else THEME["rose"]

        bar_w = plot_w // 12
        gap = (plot_w - 9 * bar_w) // 10

        theory_points = []

        for d in range(1, 10):
            obs_p = freqs.get(d, 0.0)
            th_p = theory.get(d, 0.0)

            bx1 = margin_left + gap + (d - 1) * (bar_w + gap)
            bx2 = bx1 + bar_w
            by1 = margin_top + plot_h * (1.0 - min(max_pct, obs_p) / max_pct)
            by2 = margin_top + plot_h

            # Barre observée
            self.create_rectangle(bx1, by1, bx2, by2, fill=bar_color, outline="")

            # Pourcentage au-dessus
            self.create_text(
                (bx1 + bx2) // 2, by1 - 10,
                text=f"{obs_p*100:.1f}%", fill=THEME["text_primary"],
                font=("Segoe UI", 8, "bold")
            )

            # Chiffre en bas
            self.create_text(
                (bx1 + bx2) // 2, margin_top + plot_h + 15,
                text=f"Chiffre {d}", fill=THEME["text_secondary"],
                font=("Segoe UI", 9, "bold")
            )

            # Point théorique Benford
            th_y = margin_top + plot_h * (1.0 - th_p / max_pct)
            theory_points.extend([(bx1 + bx2) // 2, th_y])

        # Tracé de la ligne théorique de Benford (Orange)
        if len(theory_points) >= 4:
            self.create_line(theory_points, fill=THEME["amber"], width=3, smooth=True)

            for i in range(0, len(theory_points), 2):
                px, py = theory_points[i], theory_points[i+1]
                self.create_oval(px - 4, py - 4, px + 4, py + 4, fill=THEME["amber"], outline="#ffffff", width=1.5)

        # Légende
        leg_x = margin_left + 10
        self.create_rectangle(leg_x, margin_top - 20, leg_x + 14, margin_top - 8, fill=bar_color, outline="")
        self.create_text(leg_x + 20, margin_top - 14, text="Fréquence observée", fill=THEME["text_primary"], anchor="w", font=("Segoe UI", 9, "bold"))

        self.create_rectangle(leg_x + 170, margin_top - 20, leg_x + 184, margin_top - 8, fill=THEME["amber"], outline="")
        self.create_text(leg_x + 190, margin_top - 14, text="Loi théorique de Benford P(d) = log10(1 + 1/d)", fill=THEME["amber"], anchor="w", font=("Segoe UI", 9, "bold"))


class BenfordView(tk.Frame):
    """Vue principale de la Loi de Benford."""
    def __init__(self, parent, on_back_to_hub: Optional[Callable] = None):
        super().__init__(parent, bg=THEME["bg_main"])
        self.on_back_to_hub = on_back_to_hub

        self.build_ui()
        self.load_dataset("fibonacci")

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
                activebackground=THEME["amber"],
                activeforeground="#ffffff",
                relief="flat",
                padx=10, pady=4,
                cursor="hand2",
                command=self.on_back_to_hub
            )
            btn_back.pack(side="left", padx=(0, 15))

        tk.Label(
            header,
            text="🔢 LA LOI DE BENFORD (Loi du Premier Chiffre)",
            font=("Segoe UI", 14, "bold"),
            fg=THEME["amber"],
            bg=THEME["bg_card"]
        ).pack(side="left")

        tk.Label(
            header,
            text="📈 Détection d'anomalies & Audit statistique",
            font=("Segoe UI", 9, "bold"),
            fg=THEME["emerald"],
            bg="#064e3b",
            padx=10, pady=4
        ).pack(side="right")

        # 2. Sélecteur de jeux de données
        selector_frame = tk.Frame(self, bg=THEME["bg_main"], padx=20, pady=10)
        selector_frame.pack(fill="x")

        tk.Label(selector_frame, text="Jeu de données à analyser :", font=("Segoe UI", 10, "bold"), fg=THEME["text_primary"], bg=THEME["bg_main"]).pack(side="left", padx=(0, 10))

        datasets = [
            ("fibonacci", "🌱 Suite de Fibonacci"),
            ("powers2", "⚡ Puissances de 2 (2ⁿ)"),
            ("cities", "🏙️ Populations de villes"),
            ("invoices", "💶 Factures comptables"),
            ("fake_uniform", "⚠️ Faux chiffres uniformes (Fraude)"),
        ]

        self.dataset_buttons = {}
        for key, label in datasets:
            btn = tk.Button(
                selector_frame, text=label, font=("Segoe UI", 9, "bold"),
                bg=THEME["bg_card"], fg=THEME["text_primary"], relief="flat", padx=10, pady=5, cursor="hand2",
                command=lambda k=key: self.load_dataset(k)
            )
            btn.pack(side="left", padx=4)
            self.dataset_buttons[key] = btn

        # 3. Zone principale divisée : Graphique à gauche, Métriques & Verdict à droite
        content_frame = tk.Frame(self, bg=THEME["bg_card"], padx=15, pady=10)
        content_frame.pack(fill="both", expand=True, padx=20, pady=(0, 12))

        split = tk.PanedWindow(content_frame, orient="horizontal", bg=THEME["bg_card"], sashwidth=4)
        split.pack(fill="both", expand=True)

        # Graphique
        self.chart = BenfordCanvasChart(split, height=360)
        split.add(self.chart, stretch="always")

        # Panneau latéral de détails & Explications
        side_panel = tk.Frame(split, bg=THEME["bg_card_alt"], padx=16, pady=12)
        split.add(side_panel, stretch="never")

        tk.Label(side_panel, text="Diagnostic Statistique :", font=("Segoe UI", 11, "bold"), fg=THEME["cyan"], bg=THEME["bg_card_alt"]).pack(anchor="w")

        self.lbl_verdict = tk.Label(side_panel, text="...", font=("Segoe UI", 11, "bold"), fg=THEME["emerald"], bg=THEME["bg_card_alt"])
        self.lbl_verdict.pack(anchor="w", pady=(4, 8))

        self.lbl_chi2 = tk.Label(side_panel, text="Statistique Chi-carré (χ²) : ...", font=("Segoe UI", 9), fg=THEME["text_secondary"], bg=THEME["bg_card_alt"])
        self.lbl_chi2.pack(anchor="w")

        self.lbl_samples = tk.Label(side_panel, text="Échantillons analysés : ...", font=("Segoe UI", 9), fg=THEME["text_secondary"], bg=THEME["bg_card_alt"])
        self.lbl_samples.pack(anchor="w", pady=(2, 10))

        tk.Frame(side_panel, height=1, bg=THEME["border"]).pack(fill="x", pady=6)

        tk.Label(side_panel, text="💡 Pourquoi le chiffre 1 apparaît à 30.1 % ?", font=("Segoe UI", 9, "bold"), fg=THEME["amber"], bg=THEME["bg_card_alt"]).pack(anchor="w")
        explain_text = (
            "Pour passer de 100 à 200, une quantité doit doubler (+100 % de croissance).\n"
            "Pour passer de 800 à 900, elle ne doit croître que de +12.5 %.\n\n"
            "Toute grandeur qui croît de façon exponentielle ou multi-échelle (populations, cours de bourse, fleuves) passe donc beaucoup plus de temps avec un premier chiffre valant 1 qu'avec un 9 !\n\n"
            "🎯 Application : Si un fraudeur invente des faux montants de factures au hasard (répartition uniforme), la loi de Benford est brisée et la fraude est immédiatement détectée."
        )
        tk.Label(side_panel, text=explain_text, font=("Segoe UI", 8), fg=THEME["text_primary"], bg=THEME["bg_card_alt"], justify="left", wraplength=260).pack(anchor="w", pady=(4, 0))

    def load_dataset(self, key: str):
        for k, btn in self.dataset_buttons.items():
            btn.config(
                bg=THEME["amber"] if k == key else THEME["bg_card"],
                fg="#451a03" if k == key else THEME["text_primary"]
            )

        if key == "fibonacci":
            data = bf.generate_fibonacci_dataset(1000)
        elif key == "powers2":
            data = bf.generate_powers_of_two_dataset(1000)
        elif key == "cities":
            data = bf.generate_city_populations_dataset(2500)
        elif key == "invoices":
            data = bf.generate_financial_invoices_dataset(2500)
        else:
            data = bf.generate_uniform_fake_dataset(2500)

        res = bf.analyze_benford_distribution(data)
        self.chart.set_data(res)

        self.lbl_verdict.config(text=res["verdict"], fg=THEME["emerald"] if res["is_conforming"] else THEME["rose"])
        self.lbl_chi2.config(text=f"Statistique Chi-carré (χ²) : {res['chi2']:.2f} (Seuil : 20.09)")
        self.lbl_samples.config(text=f"Échantillons analysés : {res['total_samples']:,} nombres")
