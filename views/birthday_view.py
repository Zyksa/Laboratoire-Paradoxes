"""
views/birthday_view.py
Vue interactive complète pour le Paradoxe des Anniversaires.
Fournit la sélection de taille de groupe (25, 50, 70, 100, 200, 400),
l'analyse des collisions, la heatmap 365 jours, le graphique théorique et la simulation Monte-Carlo.
"""

import threading
import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Dict, Optional, Callable

from theme import THEME, enable_mousewheel_scroll
import core.birthday as pm


class ProbabilityCanvasChart(tk.Canvas):
    """Graphique Canvas fluide traçant les courbes P(>=2) et P(>=3)."""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=THEME["bg_card"], highlightthickness=0, **kwargs)
        self.current_n = 25
        self.bind("<Configure>", lambda e: self.redraw())

    def set_current_n(self, n: int):
        self.current_n = n
        self.redraw()

    def redraw(self):
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 100 or h < 100:
            return

        margin_left = 60
        margin_right = 30
        margin_top = 40
        margin_bottom = 50

        plot_w = w - margin_left - margin_right
        plot_h = h - margin_top - margin_bottom
        max_n = 150

        # Zone de tracé
        self.create_rectangle(
            margin_left, margin_top, margin_left + plot_w, margin_top + plot_h,
            fill="#111827", outline=THEME["border"], width=1
        )

        # Grille horizontale
        for p_val in [0.0, 0.25, 0.50, 0.75, 1.0]:
            y = margin_top + plot_h * (1.0 - p_val)
            dash = (3, 3) if p_val in [0.25, 0.75] else ()
            color = THEME["amber"] if p_val == 0.50 else THEME["border"]
            width = 1.5 if p_val == 0.50 else 1

            self.create_line(margin_left, y, margin_left + plot_w, y, fill=color, dash=dash, width=width)
            self.create_text(
                margin_left - 10, y, text=f"{int(p_val * 100)}%",
                fill=THEME["text_secondary"] if p_val != 0.50 else THEME["amber"],
                anchor="e", font=("Segoe UI", 9)
            )
            if p_val == 0.50:
                self.create_text(
                    margin_left + plot_w - 5, y - 10, text="Seuil 50% (Paires: n=23, Triplets: n=88)",
                    fill=THEME["amber"], anchor="e", font=("Segoe UI", 8, "italic")
                )

        # Grille verticale
        for n_val in range(25, max_n + 1, 25):
            x = margin_left + (n_val / max_n) * plot_w
            self.create_line(x, margin_top, x, margin_top + plot_h, fill=THEME["border"], dash=(2, 4), width=1)
            self.create_text(x, margin_top + plot_h + 15, text=f"n={n_val}", fill=THEME["text_secondary"], anchor="n", font=("Segoe UI", 9))

        # Courbe P(>=2) en Cyan
        p2_pts = []
        for n in range(1, max_n + 1):
            p = pm.calculate_theoretical_prob_pair(n)
            p2_pts.extend([margin_left + (n / max_n) * plot_w, margin_top + plot_h * (1.0 - p)])
        if len(p2_pts) >= 4:
            self.create_line(p2_pts, fill=THEME["cyan"], width=3, smooth=True)

        # Courbe P(>=3) en Ambre
        p3_pts = []
        for n in range(1, max_n + 1):
            p = pm.calculate_theoretical_prob_triplet(n)
            p3_pts.extend([margin_left + (n / max_n) * plot_w, margin_top + plot_h * (1.0 - p)])
        if len(p3_pts) >= 4:
            self.create_line(p3_pts, fill=THEME["amber"], width=3, smooth=True)

        # Marqueur dynamique
        disp_n = min(self.current_n, max_n)
        curr_x = margin_left + (disp_n / max_n) * plot_w
        self.create_line(curr_x, margin_top, curr_x, margin_top + plot_h, fill="#ffffff", width=1.5, dash=(4, 2))

        p2_curr = pm.calculate_theoretical_prob_pair(self.current_n)
        p3_curr = pm.calculate_theoretical_prob_triplet(self.current_n)

        y2 = margin_top + plot_h * (1.0 - min(1.0, p2_curr))
        y3 = margin_top + plot_h * (1.0 - min(1.0, p3_curr))

        self.create_oval(curr_x - 6, y2 - 6, curr_x + 6, y2 + 6, fill=THEME["cyan"], outline="#ffffff", width=2)
        self.create_oval(curr_x - 6, y3 - 6, curr_x + 6, y3 + 6, fill=THEME["amber"], outline="#ffffff", width=2)

        # En-tête et légende
        self.create_text(
            margin_left + 10, margin_top - 20,
            text="Courbes Théoriques : Probabilité d'une collision selon la taille du groupe (n)",
            fill=THEME["text_primary"], anchor="w", font=("Segoe UI", 10, "bold")
        )

        leg_x = margin_left + plot_w - 280
        self.create_rectangle(leg_x, margin_top - 26, leg_x + 14, margin_top - 14, fill=THEME["cyan"], outline="")
        self.create_text(leg_x + 20, margin_top - 20, text="P(≥ 2 personnes)", fill=THEME["cyan"], anchor="w", font=("Segoe UI", 9, "bold"))
        self.create_rectangle(leg_x + 140, margin_top - 26, leg_x + 154, margin_top - 14, fill=THEME["amber"], outline="")
        self.create_text(leg_x + 160, margin_top - 20, text="P(≥ 3 personnes)", fill=THEME["amber"], anchor="w", font=("Segoe UI", 9, "bold"))

        box_text = f"Groupe actuel n = {self.current_n}  |  P(≥2) = {p2_curr*100:.2f}%  |  P(≥3) = {p3_curr*100:.2f}%"
        self.create_text(w // 2, margin_top + plot_h + 35, text=box_text, fill="#ffffff", font=("Segoe UI", 10, "bold"), anchor="center")


class CalendarHeatmapCanvas(tk.Canvas):
    """Grille annuelle 365 jours interactive."""
    def __init__(self, parent, on_day_click=None, **kwargs):
        super().__init__(parent, bg=THEME["bg_card"], highlightthickness=0, **kwargs)
        self.day_counts: Dict[int, List[pm.Person]] = {}
        self.on_day_click = on_day_click
        self.cell_boxes = []
        self.bind("<Configure>", lambda e: self.redraw())
        self.bind("<Button-1>", self.on_click)

    def set_data(self, persons: List[pm.Person]):
        self.day_counts = {}
        for p in persons:
            self.day_counts.setdefault(p.day_index, []).append(p)
        self.redraw()

    def on_click(self, event):
        for x1, y1, x2, y2, day_idx in self.cell_boxes:
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                if self.on_day_click:
                    persons = self.day_counts.get(day_idx, [])
                    d, m, date_str, date_text = pm.day_index_to_date(day_idx)
                    self.on_day_click(date_str, date_text, persons)
                break

    def redraw(self):
        self.delete("all")
        self.cell_boxes.clear()
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 100 or h < 100:
            return

        cols = 12
        margin_x, margin_y = 20, 40
        gap_x, gap_y = 6, 3
        avail_w = w - 2 * margin_x - (cols - 1) * gap_x
        col_w = max(30, avail_w // cols)
        avail_h = h - margin_y - 60
        cell_h = max(10, min(18, avail_h // 31))

        self.create_text(
            margin_x, 18,
            text="📅 Répartition Annuelle (365 jours) - Cliquez sur une case pour afficher les détails",
            fill=THEME["text_primary"], anchor="w", font=("Segoe UI", 10, "bold")
        )

        day_idx_counter = 0
        for m in range(1, 13):
            col_x = margin_x + (m - 1) * (col_w + gap_x)
            self.create_text(
                col_x + col_w // 2, margin_y - 12,
                text=pm.FRENCH_MONTHS_SHORT[m],
                fill=THEME["cyan"], font=("Segoe UI", 9, "bold"), anchor="center"
            )

            for d in range(1, pm.MONTH_DAYS[m] + 1):
                y1 = margin_y + (d - 1) * (cell_h + gap_y)
                y2 = y1 + cell_h
                x1, x2 = col_x, col_x + col_w

                count = len(self.day_counts.get(day_idx_counter, []))
                if count == 0:
                    fc, oc = "#111827", "#1f2937"
                elif count == 1:
                    fc, oc = "#0369a1", "#0284c7"
                elif count == 2:
                    fc, oc = THEME["emerald"], "#34d399"
                elif count == 3:
                    fc, oc = THEME["amber"], "#fbbf24"
                else:
                    fc, oc = THEME["rose"], "#f87171"

                self.create_rectangle(x1, y1, x2, y2, fill=fc, outline=oc, width=1)

                if count >= 2:
                    self.create_text(
                        (x1 + x2) // 2, (y1 + y2) // 2,
                        text=f"{d} (x{count})",
                        fill="#000000" if count in [2, 3] else "#ffffff",
                        font=("Segoe UI", 7, "bold")
                    )

                self.cell_boxes.append((x1, y1, x2, y2, day_idx_counter))
                day_idx_counter += 1

        # Légende
        leg_y = h - 25
        leg_items = [
            ("#111827", "#374151", "0 personne"),
            ("#0369a1", "#0284c7", "1 personne (unique)"),
            (THEME["emerald"], "#34d399", "2 personnes (Paire)"),
            (THEME["amber"], "#fbbf24", "3 personnes (Triplet !)"),
            (THEME["rose"], "#f87171", "4+ personnes"),
        ]
        cur_x = margin_x
        for fill_c, out_c, label in leg_items:
            self.create_rectangle(cur_x, leg_y - 6, cur_x + 14, leg_y + 6, fill=fill_c, outline=out_c)
            self.create_text(cur_x + 20, leg_y, text=label, fill=THEME["text_secondary"], anchor="w", font=("Segoe UI", 8))
            cur_x += 165


class BirthdayParadoxView(tk.Frame):
    """Vue principale pour le Paradoxe des Anniversaires."""
    def __init__(self, parent, on_back_to_hub: Optional[Callable] = None):
        super().__init__(parent, bg=THEME["bg_main"])
        self.on_back_to_hub = on_back_to_hub

        self.current_group_size = 25
        self.current_persons: List[pm.Person] = []
        self.analysis_result: Optional[pm.BirthdayAnalysisResult] = None

        self.build_ui()
        self.generate_new_group(25)

    def build_ui(self):
        # 1. En-tête supérieur avec bouton Retour Hub
        header = tk.Frame(self, bg=THEME["bg_card"], padx=20, pady=10, highlightthickness=1, highlightbackground=THEME["border"])
        header.pack(fill="x")

        if self.on_back_to_hub:
            btn_back = tk.Button(
                header,
                text="🏠 Hub des Paradoxes",
                font=("Segoe UI", 9, "bold"),
                bg=THEME["bg_card_alt"],
                fg=THEME["text_primary"],
                activebackground=THEME["cyan"],
                activeforeground="#ffffff",
                relief="flat",
                padx=10, pady=4,
                cursor="hand2",
                command=self.on_back_to_hub
            )
            btn_back.pack(side="left", padx=(0, 15))

        tk.Label(
            header,
            text="🎂 PARADOXE DES ANNIVERSAIRES (Paires & Triplets)",
            font=("Segoe UI", 14, "bold"),
            fg=THEME["cyan"],
            bg=THEME["bg_card"]
        ).pack(side="left")

        tk.Label(
            header,
            text="🔒 secrets CSPRNG (Aléatoire Parfait)",
            font=("Segoe UI", 9, "bold"),
            fg=THEME["emerald"],
            bg="#064e3b",
            padx=10, pady=4
        ).pack(side="right")

        # 2. Barre de commandes
        controls = tk.Frame(self, bg=THEME["bg_main"], padx=20, pady=10)
        controls.pack(fill="x")

        tk.Label(controls, text="Taille du groupe :", font=("Segoe UI", 10, "bold"), fg=THEME["text_primary"], bg=THEME["bg_main"]).pack(side="left", padx=(0, 10))

        preset_sizes = [25, 50, 70, 100, 200, 400]
        self.preset_buttons = {}
        for sz in preset_sizes:
            b = tk.Button(
                controls, text=f"{sz} pers.", font=("Segoe UI", 9, "bold"),
                bg=THEME["bg_card"], fg=THEME["text_primary"], relief="flat", padx=10, pady=5, cursor="hand2",
                command=lambda s=sz: self.generate_new_group(s)
            )
            b.pack(side="left", padx=3)
            self.preset_buttons[sz] = b

        tk.Frame(controls, width=2, bg=THEME["border"], height=20).pack(side="left", padx=12)

        self.custom_size_var = tk.IntVar(value=25)
        tk.Label(controls, text="Autre :", font=("Segoe UI", 9), fg=THEME["text_secondary"], bg=THEME["bg_main"]).pack(side="left", padx=(0, 4))
        tk.Spinbox(controls, from_=2, to=1000, textvariable=self.custom_size_var, width=5, font=("Segoe UI", 9), bg=THEME["bg_card"], fg=THEME["text_primary"], relief="flat").pack(side="left", padx=(0, 6))
        tk.Button(controls, text="Appliquer", font=("Segoe UI", 9, "bold"), bg=THEME["bg_card_alt"], fg=THEME["text_primary"], relief="flat", padx=8, pady=4, cursor="hand2", command=lambda: self.generate_new_group(self.custom_size_var.get())).pack(side="left")

        tk.Button(
            controls, text="🎲 NOUVEAU TIRAGE ALÉATOIRE", font=("Segoe UI", 10, "bold"),
            bg=THEME["cyan"], fg="#042f2e", relief="flat", padx=14, pady=5, cursor="hand2",
            command=lambda: self.generate_new_group(self.current_group_size)
        ).pack(side="right")

        # 3. KPI Cards
        self.cards_frame = tk.Frame(self, bg=THEME["bg_main"], padx=20, pady=4)
        self.cards_frame.pack(fill="x")
        self.build_kpi_cards()

        # 4. Notebook
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=(8, 12))

        # Onglet 1 : Collisions
        self.tab_collisions = tk.Frame(self.notebook, bg=THEME["bg_card"])
        self.notebook.add(self.tab_collisions, text="  🎯 Collisions & Dates Partagées  ")
        self.build_tab_collisions()

        # Onglet 2 : Annuaire
        self.tab_all_persons = tk.Frame(self.notebook, bg=THEME["bg_card"])
        self.notebook.add(self.tab_all_persons, text="  👥 Liste des Individus  ")
        self.build_tab_all_persons()

        # Onglet 3 : Calendrier Heatmap
        self.tab_calendar = tk.Frame(self.notebook, bg=THEME["bg_card"])
        self.notebook.add(self.tab_calendar, text="  📅 Calendrier Annuel (Heatmap)  ")
        self.build_tab_calendar()

        # Onglet 4 : Courbes
        self.tab_charts = tk.Frame(self.notebook, bg=THEME["bg_card"])
        self.notebook.add(self.tab_charts, text="  📈 Courbes Mathématiques  ")
        self.build_tab_charts()

        # Onglet 5 : Monte Carlo
        self.tab_monte_carlo = tk.Frame(self.notebook, bg=THEME["bg_card"])
        self.notebook.add(self.tab_monte_carlo, text="  🧪 Expérience Monte-Carlo  ")
        self.build_tab_monte_carlo()

    def build_kpi_cards(self):
        self.cards_frame.columnconfigure((0, 1, 2, 3, 4), weight=1, uniform="kpi")
        self.kpi_widgets = {}

        configs = [
            ("card_size", "TAILLE DU GROUPE", "25 personnes", "Aléatoire parfait", THEME["cyan"]),
            ("card_p2", "PROBABILITÉ THÉORIQUE P(≥ 2)", "56.87 %", "Paires partagées", THEME["cyan"]),
            ("card_p3", "PROBABILITÉ THÉORIQUE P(≥ 3)", "1.64 %", "Triplets partagés", THEME["amber"]),
            ("card_cols", "COLLISIONS OBSERVÉES", "0 date", "Tirage en direct", THEME["emerald"]),
            ("card_max", "RECORD SUR 1 DATE", "1 pers. max", "Aucun doublon", THEME["purple"]),
        ]

        for i, (key, title, val_def, sub_def, color) in enumerate(configs):
            card = tk.Frame(self.cards_frame, bg=THEME["bg_card"], padx=12, pady=8, highlightthickness=1, highlightbackground=THEME["border"])
            card.grid(row=0, column=i, padx=4, sticky="nsew")

            tk.Label(card, text=title, font=("Segoe UI", 8, "bold"), fg=THEME["text_secondary"], bg=THEME["bg_card"]).pack(anchor="w")
            lbl_v = tk.Label(card, text=val_def, font=("Segoe UI", 13, "bold"), fg=color, bg=THEME["bg_card"])
            lbl_v.pack(anchor="w", pady=(2, 0))
            lbl_s = tk.Label(card, text=sub_def, font=("Segoe UI", 8), fg=THEME["text_muted"], bg=THEME["bg_card"])
            lbl_s.pack(anchor="w")
            self.kpi_widgets[key] = (lbl_v, lbl_s)

    def build_tab_collisions(self):
        top_bar = tk.Frame(self.tab_collisions, bg=THEME["bg_card_alt"], padx=15, pady=6)
        top_bar.pack(fill="x")

        tk.Label(top_bar, text="🎯 Dates d'anniversaires partagées dans ce tirage", font=("Segoe UI", 10, "bold"), fg=THEME["text_primary"], bg=THEME["bg_card_alt"]).pack(side="left")

        self.col_filter_var = tk.StringVar(value="ALL")
        tk.Radiobutton(top_bar, text="Toutes les collisions", variable=self.col_filter_var, value="ALL", bg=THEME["bg_card_alt"], fg=THEME["text_primary"], selectcolor=THEME["bg_main"], font=("Segoe UI", 9), command=self.refresh_collisions_view).pack(side="right", padx=5)
        tk.Radiobutton(top_bar, text="Uniquement Triplets+ (≥3)", variable=self.col_filter_var, value="TRIPLETS", bg=THEME["bg_card_alt"], fg=THEME["amber"], selectcolor=THEME["bg_main"], font=("Segoe UI", 9, "bold"), command=self.refresh_collisions_view).pack(side="right", padx=5)

        container = tk.Frame(self.tab_collisions, bg=THEME["bg_card"])
        container.pack(fill="both", expand=True, padx=10, pady=8)

        self.canvas_cols = tk.Canvas(container, bg=THEME["bg_card"], highlightthickness=0)
        self.scrollbar_cols = ttk.Scrollbar(container, orient="vertical", command=self.canvas_cols.yview)

        self.scrollable_cols_frame = tk.Frame(self.canvas_cols, bg=THEME["bg_card"])
        self.scrollable_cols_frame.bind("<Configure>", lambda e: self.canvas_cols.configure(scrollregion=self.canvas_cols.bbox("all")))

        self.canvas_cols_window = self.canvas_cols.create_window((0, 0), window=self.scrollable_cols_frame, anchor="nw")
        self.canvas_cols.configure(yscrollcommand=self.scrollbar_cols.set)

        self.canvas_cols.pack(side="left", fill="both", expand=True)
        self.scrollbar_cols.pack(side="right", fill="y")
        self.canvas_cols.bind("<Configure>", lambda e: self.canvas_cols.itemconfig(self.canvas_cols_window, width=e.width))

        # Activation du défilement fluide à la molette sur tout l'onglet
        enable_mousewheel_scroll(self.canvas_cols, self.tab_collisions)

    def refresh_collisions_view(self):
        for child in self.scrollable_cols_frame.winfo_children():
            child.destroy()

        if not self.analysis_result or not self.analysis_result.collisions:
            empty = tk.Frame(self.scrollable_cols_frame, bg=THEME["bg_card"], pady=40)
            empty.pack(fill="both", expand=True)
            tk.Label(empty, text="🕊️ Aucune date partagée dans ce tirage !", font=("Segoe UI", 13, "bold"), fg=THEME["text_secondary"], bg=THEME["bg_card"]).pack()
            p2 = self.analysis_result.prob_theory_2 if self.analysis_result else 0
            tk.Label(empty, text=f"Pour n = {self.current_group_size}, P(≥2) = {p2*100:.2f}%. Relancez un tirage !", font=("Segoe UI", 10), fg=THEME["text_muted"], bg=THEME["bg_card"]).pack(pady=4)
            return

        displayed = self.analysis_result.collisions
        if self.col_filter_var.get() == "TRIPLETS":
            displayed = [c for c in displayed if c.count >= 3]

        if not displayed:
            empty = tk.Frame(self.scrollable_cols_frame, bg=THEME["bg_card"], pady=30)
            empty.pack(fill="both", expand=True)
            tk.Label(empty, text="⚡ Aucun triplet dans ce tirage spécifique.", font=("Segoe UI", 12, "bold"), fg=THEME["amber"], bg=THEME["bg_card"]).pack()
            return

        for col in displayed:
            if col.count == 2:
                badge_bg, badge_fg, type_str, border_col = "#065f46", "#34d399", "🔵 PAIRE (2 personnes)", THEME["emerald"]
            elif col.count == 3:
                badge_bg, badge_fg, type_str, border_col = "#78350f", "#fbbf24", "🔥 TRIPLET (3 personnes !)", THEME["amber"]
            else:
                badge_bg, badge_fg, type_str, border_col = "#881337", "#f87171", f"⚡ GRANDE COLLISION ({col.count} personnes !)", THEME["rose"]

            card = tk.Frame(self.scrollable_cols_frame, bg="#111827", padx=14, pady=10, highlightthickness=2, highlightbackground=border_col)
            card.pack(fill="x", padx=4, pady=5)

            head = tk.Frame(card, bg="#111827")
            head.pack(fill="x")

            tk.Label(head, text=f"🎂 {col.date_str}", font=("Segoe UI", 13, "bold"), fg=THEME["text_primary"], bg="#111827").pack(side="left")
            tk.Label(head, text=f"({col.date_text})", font=("Segoe UI", 10), fg=THEME["text_secondary"], bg="#111827").pack(side="left", padx=8)
            tk.Label(head, text=type_str, font=("Segoe UI", 8, "bold"), fg=badge_fg, bg=badge_bg, padx=8, pady=2).pack(side="right")

            tk.Frame(card, height=1, bg=THEME["border"]).pack(fill="x", pady=6)

            p_frame = tk.Frame(card, bg="#111827")
            p_frame.pack(fill="x")

            for p in col.persons:
                p_tag = tk.Frame(p_frame, bg=THEME["bg_card_alt"], padx=8, pady=4, highlightthickness=1, highlightbackground=border_col)
                p_tag.pack(side="left", padx=4, pady=2)
                tk.Label(p_tag, text=f"👤 {p.name}", font=("Segoe UI", 9, "bold"), fg="#ffffff", bg=THEME["bg_card_alt"]).pack(anchor="w")
                tk.Label(p_tag, text=f"ID #{p.id}", font=("Segoe UI", 8), fg=THEME["text_secondary"], bg=THEME["bg_card_alt"]).pack(anchor="w")

    def build_tab_all_persons(self):
        tools = tk.Frame(self.tab_all_persons, bg=THEME["bg_card_alt"], padx=15, pady=6)
        tools.pack(fill="x")

        tk.Label(tools, text="Filtre :", font=("Segoe UI", 9, "bold"), fg=THEME["text_primary"], bg=THEME["bg_card_alt"]).pack(side="left", padx=(0, 8))
        self.person_filter_var = tk.StringVar(value="ALL")
        for val, lbl in [("ALL", "Tous"), ("COLLISIONS", "Collisions (≥2)"), ("TRIPLETS", "Triplets (≥3)")]:
            tk.Radiobutton(tools, text=lbl, variable=self.person_filter_var, value=val, bg=THEME["bg_card_alt"], fg=THEME["text_primary"], selectcolor=THEME["bg_main"], font=("Segoe UI", 9), command=self.refresh_persons_table).pack(side="left", padx=4)

        tk.Label(tools, text="Rechercher :", font=("Segoe UI", 9), fg=THEME["text_secondary"], bg=THEME["bg_card_alt"]).pack(side="right", padx=(8, 4))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.refresh_persons_table())
        tk.Entry(tools, textvariable=self.search_var, bg=THEME["bg_input"], fg=THEME["text_primary"], insertbackground="#ffffff", width=14).pack(side="right")

        table_frame = tk.Frame(self.tab_all_persons, bg=THEME["bg_card"])
        table_frame.pack(fill="both", expand=True, padx=10, pady=8)

        cols = ("id", "name", "date", "date_text", "status", "shared_with")
        self.tree_persons = ttk.Treeview(table_frame, columns=cols, show="headings", selectmode="browse")

        self.tree_persons.heading("id", text="ID #")
        self.tree_persons.heading("name", text="Individu")
        self.tree_persons.heading("date", text="Date (JJ/MM)")
        self.tree_persons.heading("date_text", text="Date en clair")
        self.tree_persons.heading("status", text="Statut Collision")
        self.tree_persons.heading("shared_with", text="Partagé avec")

        self.tree_persons.column("id", width=50, anchor="center")
        self.tree_persons.column("name", width=160, anchor="w")
        self.tree_persons.column("date", width=90, anchor="center")
        self.tree_persons.column("date_text", width=150, anchor="w")
        self.tree_persons.column("status", width=160, anchor="center")
        self.tree_persons.column("shared_with", width=300, anchor="w")

        self.tree_persons.tag_configure("unique", background="#1e293b", foreground="#94a3b8")
        self.tree_persons.tag_configure("pair", background="#064e3b", foreground="#34d399")
        self.tree_persons.tag_configure("triplet", background="#78350f", foreground="#fbbf24")
        self.tree_persons.tag_configure("quad", background="#881337", foreground="#f87171")

        tree_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree_persons.yview)
        self.tree_persons.configure(yscrollcommand=tree_scroll.set)
        self.tree_persons.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")

    def refresh_persons_table(self):
        for row in self.tree_persons.get_children():
            self.tree_persons.delete(row)

        if not self.analysis_result:
            return

        date_map = {}
        for p in self.analysis_result.persons:
            date_map.setdefault(p.date_str, []).append(p)

        f_mode = self.person_filter_var.get()
        sq = self.search_var.get().strip().lower()

        for p in self.analysis_result.persons:
            grp = date_map[p.date_str]
            cnt = len(grp)

            if f_mode == "COLLISIONS" and cnt < 2:
                continue
            if f_mode == "TRIPLETS" and cnt < 3:
                continue
            if sq and not (sq in str(p.id) or sq in p.name.lower() or sq in p.date_str or sq in p.date_text.lower()):
                continue

            if cnt == 1:
                status, tag, others = "⚪ Unique", "unique", "-"
            elif cnt == 2:
                status, tag, others = "🔵 PAIRE", "pair", ", ".join([f"#{o.id} {o.name}" for o in grp if o.id != p.id])
            elif cnt == 3:
                status, tag, others = "🔥 TRIPLET", "triplet", ", ".join([f"#{o.id} {o.name}" for o in grp if o.id != p.id])
            else:
                status, tag, others = f"⚡ QUAD+ (x{cnt})", "quad", ", ".join([f"#{o.id} {o.name}" for o in grp if o.id != p.id])

            self.tree_persons.insert("", "end", values=(p.id, p.name, p.date_str, p.date_text, status, others), tags=(tag,))

    def build_tab_calendar(self):
        self.calendar_canvas = CalendarHeatmapCanvas(self.tab_calendar, on_day_click=self.on_calendar_day_clicked)
        self.calendar_canvas.pack(fill="both", expand=True, padx=10, pady=10)

    def on_calendar_day_clicked(self, date_str: str, date_text: str, persons: List[pm.Person]):
        if not persons:
            messagebox.showinfo(f"Date : {date_str}", f"Aucun individu né le {date_text}.")
        else:
            names = "\n".join([f"• #{p.id} : {p.name}" for p in persons])
            messagebox.showinfo(f"Date : {date_str} ({date_text})", f"{len(persons)} individu(s) né(s) ce jour :\n\n{names}")

    def build_tab_charts(self):
        split = tk.PanedWindow(self.tab_charts, orient="vertical", bg=THEME["bg_card"], sashwidth=4)
        split.pack(fill="both", expand=True, padx=10, pady=10)

        self.prob_chart = ProbabilityCanvasChart(split, height=340)
        split.add(self.prob_chart, stretch="always")

        info = tk.Frame(split, bg=THEME["bg_card_alt"], padx=14, pady=10)
        split.add(info, stretch="never")

        tk.Label(info, text="🧠 L'explication mathématique :", font=("Segoe UI", 10, "bold"), fg=THEME["cyan"], bg=THEME["bg_card_alt"]).pack(anchor="w")
        txt = (
            "• Paires P(≥2) : Le nombre de paires uniques est C(n, 2) = n × (n - 1) / 2.\n"
            "  Pour n = 23 : 253 paires -> P = 50.73% !  |  Pour n = 50 : 1 225 paires -> P = 97.04%.\n"
            "• Triplets P(≥3) : Le nombre de triplets C(n, 3) grandit en O(n³).\n"
            "  Pour n = 70 : P = 30.65%  |  Pour n = 88 : P = 51.11% (Seuil 50% dépassé)  |  Pour n = 100 : P = 64.59%."
        )
        tk.Label(info, text=txt, font=("Consolas", 9), fg=THEME["text_primary"], bg=THEME["bg_card_alt"], justify="left").pack(anchor="w", pady=(4, 0))

    def build_tab_monte_carlo(self):
        ctrl = tk.Frame(self.tab_monte_carlo, bg=THEME["bg_card_alt"], padx=14, pady=10)
        ctrl.pack(fill="x", padx=10, pady=8)

        tk.Label(ctrl, text="Simulateur Monte-Carlo (Validation par la Loi des Grands Nombres)", font=("Segoe UI", 10, "bold"), fg=THEME["text_primary"], bg=THEME["bg_card_alt"]).pack(anchor="w")

        btn_row = tk.Frame(ctrl, bg=THEME["bg_card_alt"])
        btn_row.pack(anchor="w", pady=(6, 0))

        self.mc_trials_var = tk.IntVar(value=2000)
        for tr in [1000, 2000, 5000, 10000]:
            tk.Radiobutton(btn_row, text=f"{tr:,} tirages", variable=self.mc_trials_var, value=tr, bg=THEME["bg_card_alt"], fg=THEME["text_primary"], selectcolor=THEME["bg_main"], font=("Segoe UI", 9)).pack(side="left", padx=4)

        self.btn_run_mc = tk.Button(btn_row, text="⚡ LANCER LA SIMULATION", font=("Segoe UI", 9, "bold"), bg=THEME["amber"], fg="#451a03", relief="flat", padx=14, pady=4, cursor="hand2", command=self.start_monte_carlo)
        self.btn_run_mc.pack(side="left", padx=15)

        self.progress_mc = ttk.Progressbar(self.tab_monte_carlo, style="Custom.Horizontal.TProgressbar", mode="indeterminate")
        self.progress_mc.pack(fill="x", padx=12, pady=4)

        self.mc_results_frame = tk.Frame(self.tab_monte_carlo, bg=THEME["bg_card"], padx=14, pady=8)
        self.mc_results_frame.pack(fill="both", expand=True, padx=10, pady=4)

        self.lbl_mc_status = tk.Label(self.mc_results_frame, text="Cliquez sur 'Lancer la simulation' pour exécuter les tirages.", font=("Segoe UI", 10), fg=THEME["text_secondary"], bg=THEME["bg_card"])
        self.lbl_mc_status.pack(anchor="w", pady=8)

    def start_monte_carlo(self):
        self.btn_run_mc.config(state="disabled")
        self.progress_mc.start(10)
        self.lbl_mc_status.config(text="⏳ Simulation en cours avec le générateur cryptographique...")
        trials, sz = self.mc_trials_var.get(), self.current_group_size

        def worker():
            res = pm.run_monte_carlo_simulation(sz, trials)
            self.after(0, lambda: self.display_monte_carlo(res))

        threading.Thread(target=worker, daemon=True).start()

    def display_monte_carlo(self, res: Dict):
        self.progress_mc.stop()
        self.btn_run_mc.config(state="normal")
        for child in self.mc_results_frame.winfo_children():
            child.destroy()

        n, trials = res["group_size"], res["trials"]
        tk.Label(self.mc_results_frame, text=f"📊 Résultats Monte-Carlo ({trials:,} tirages de groupes de {n} personnes)", font=("Segoe UI", 11, "bold"), fg=THEME["cyan"], bg=THEME["bg_card"]).pack(anchor="w", pady=(0, 6))

        card = tk.Frame(self.mc_results_frame, bg="#111827", padx=14, pady=10, highlightthickness=1, highlightbackground=THEME["border"])
        card.pack(fill="x", pady=4)

        r1 = tk.Frame(card, bg="#111827")
        r1.pack(fill="x", pady=2)
        tk.Label(r1, text="🔵 Paires P(≥ 2) :", font=("Segoe UI", 10, "bold"), fg=THEME["cyan"], bg="#111827", width=22, anchor="w").pack(side="left")
        tk.Label(r1, text=f"Empirique : {res['p2_empirical']*100:6.2f}%", font=("Segoe UI", 10, "bold"), fg="#ffffff", bg="#111827").pack(side="left", padx=10)
        tk.Label(r1, text=f"|  Théorie : {res['p2_theory']*100:6.2f}%", font=("Segoe UI", 10), fg=THEME["text_secondary"], bg="#111827").pack(side="left", padx=10)
        tk.Label(r1, text=f"|  Écart : {res['p2_diff']*100:4.2f}%", font=("Segoe UI", 9), fg=THEME["emerald"], bg="#111827").pack(side="left", padx=10)

        r2 = tk.Frame(card, bg="#111827")
        r2.pack(fill="x", pady=2)
        tk.Label(r2, text="🔥 Triplets P(≥ 3) :", font=("Segoe UI", 10, "bold"), fg=THEME["amber"], bg="#111827", width=22, anchor="w").pack(side="left")
        tk.Label(r2, text=f"Empirique : {res['p3_empirical']*100:6.2f}%", font=("Segoe UI", 10, "bold"), fg="#ffffff", bg="#111827").pack(side="left", padx=10)
        tk.Label(r2, text=f"|  Théorie : {res['p3_theory']*100:6.2f}%", font=("Segoe UI", 10), fg=THEME["text_secondary"], bg="#111827").pack(side="left", padx=10)
        tk.Label(r2, text=f"|  Écart : {res['p3_diff']*100:4.2f}%", font=("Segoe UI", 9), fg=THEME["emerald"], bg="#111827").pack(side="left", padx=10)

    def generate_new_group(self, size: int):
        size = max(2, min(2000, size))
        self.current_group_size = size
        self.custom_size_var.set(size)

        for sz, btn in self.preset_buttons.items():
            btn.config(bg=THEME["cyan"] if sz == size else THEME["bg_card"], fg="#042f2e" if sz == size else THEME["text_primary"])

        self.current_persons = pm.generate_perfect_random_birthdays(size)
        self.analysis_result = pm.analyze_birthdays(self.current_persons)

        self.update_kpi_cards()
        self.refresh_collisions_view()
        self.refresh_persons_table()
        self.calendar_canvas.set_data(self.current_persons)
        self.prob_chart.set_current_n(size)

    def update_kpi_cards(self):
        if not self.analysis_result:
            return
        res = self.analysis_result

        self.kpi_widgets["card_size"][0].config(text=f"{res.group_size} personnes")
        self.kpi_widgets["card_size"][1].config(text=f"{res.total_unique_dates} dates distinctes")

        self.kpi_widgets["card_p2"][0].config(text=f"{res.prob_theory_2 * 100:6.2f} %")
        self.kpi_widgets["card_p2"][1].config(
            text=f"✅ OUI ({res.total_colliding_dates} partages)" if res.has_pair_collision else "❌ Aucune paire",
            fg=THEME["emerald"] if res.has_pair_collision else THEME["text_muted"]
        )

        self.kpi_widgets["card_p3"][0].config(text=f"{res.prob_theory_3 * 100:6.2f} %")
        self.kpi_widgets["card_p3"][1].config(
            text=f"🔥 OUI ({res.triplets_count + res.quads_plus_count} triplets+)" if res.has_triplet_collision else "⚪ Aucun triplet",
            fg=THEME["amber"] if res.has_triplet_collision else THEME["text_muted"]
        )

        self.kpi_widgets["card_cols"][0].config(text=f"{res.total_colliding_dates} date(s)")
        self.kpi_widgets["card_cols"][1].config(text=f"{res.total_persons_in_collisions} personnes concernées")

        self.kpi_widgets["card_max"][0].config(text=f"{res.max_shared_on_single_date} pers. max")
        sub_max = f"le {res.collisions[0].date_str}" if res.collisions else "sur un même jour"
        self.kpi_widgets["card_max"][1].config(text=sub_max)
