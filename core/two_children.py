"""
core/two_children.py
Moteur de calcul et de simulation pour le Paradoxe des Deux Enfants (Boy or Girl Paradox).
Explore les 3 variantes classiques (au moins un garçon, l'aîné est un garçon, garçon né un mardi).
"""

import secrets
from typing import Dict, List, Tuple


DAYS_OF_WEEK = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]


def simulate_two_children_paradox(num_families: int = 50000) -> Dict:
    """
    Simule `num_families` familles de deux enfants avec sexe (G/F) et jour de naissance (0 à 6)
    pour mesurer empiriquement la probabilité d'avoir 2 garçons selon différentes conditions.
    """
    # Compteurs pour les 3 scénarios
    # Scénario 1 : "Au moins un garçon"
    s1_total = 0
    s1_two_boys = 0

    # Scénario 2 : "L'aîné est un garçon"
    s2_total = 0
    s2_two_boys = 0

    # Scénario 3 : "Au moins un garçon né un Mardi"
    s3_total = 0
    s3_two_boys = 0

    for _ in range(num_families):
        # 0 = Garçon, 1 = Fille
        sex1 = secrets.randbelow(2)
        sex2 = secrets.randbelow(2)
        day1 = secrets.randbelow(7)  # 0: Lun, 1: Mar, ...
        day2 = secrets.randbelow(7)

        is_g1 = (sex1 == 0)
        is_g2 = (sex2 == 0)
        both_boys = is_g1 and is_g2

        # Scénario 1 : Au moins un garçon
        if is_g1 or is_g2:
            s1_total += 1
            if both_boys:
                s1_two_boys += 1

        # Scénario 2 : L'aîné (enfant 1) est un garçon
        if is_g1:
            s2_total += 1
            if both_boys:
                s2_two_boys += 1

        # Scénario 3 : Au moins un garçon né un Mardi (day == 1)
        g_mardi1 = is_g1 and (day1 == 1)
        g_mardi2 = is_g2 and (day2 == 1)
        if g_mardi1 or g_mardi2:
            s3_total += 1
            if both_boys:
                s3_two_boys += 1

    return {
        "num_families": num_families,
        # Scénario 1
        "s1_total": s1_total,
        "s1_two_boys": s1_two_boys,
        "s1_rate": s1_two_boys / s1_total if s1_total else 0,
        "s1_theory": 1.0 / 3.0,
        # Scénario 2
        "s2_total": s2_total,
        "s2_two_boys": s2_two_boys,
        "s2_rate": s2_two_boys / s2_total if s2_total else 0,
        "s2_theory": 1.0 / 2.0,
        # Scénario 3
        "s3_total": s3_total,
        "s3_two_boys": s3_two_boys,
        "s3_rate": s3_two_boys / s3_total if s3_total else 0,
        "s3_theory": 13.0 / 27.0,
    }
