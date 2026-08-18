"""
core/simpson.py
Moteur de données et d'analyse pour le Paradoxe de Simpson (Inversion de tendance statistique).
Démontre l'effet des variables confondantes sur la comparaison de deux traitements médicaux.
"""

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class TrialSubgroup:
    name: str
    desc: str
    treat_a_success: int
    treat_a_total: int
    treat_b_success: int
    treat_b_total: int

    @property
    def treat_a_rate(self) -> float:
        return self.treat_a_success / self.treat_a_total if self.treat_a_total else 0

    @property
    def treat_b_rate(self) -> float:
        return self.treat_b_success / self.treat_b_total if self.treat_b_total else 0

    @property
    def winner(self) -> str:
        return "Traitement A" if self.treat_a_rate > self.treat_b_rate else "Traitement B"


def get_classic_simpson_example() -> Dict:
    """
    Retourne le cas clinique classique où le Traitement A est supérieur
    dans chaque groupe séparé mais inférieur dans la somme globale.
    """
    g1 = TrialSubgroup(
        name="Cas Bénins (Légers)",
        desc="Patients jeunes ou sans comorbidités",
        treat_a_success=81,
        treat_a_total=87,     # 93.1 %
        treat_b_success=234,
        treat_b_total=270     # 86.7 %
    )

    g2 = TrialSubgroup(
        name="Cas Graves (Sévères)",
        desc="Patients à risque ou avec complications",
        treat_a_success=192,
        treat_a_total=263,    # 73.0 %
        treat_b_success=55,
        treat_b_total=80      # 68.8 %
    )

    total_a_success = g1.treat_a_success + g2.treat_a_success
    total_a_total = g1.treat_a_total + g2.treat_a_total
    total_b_success = g1.treat_b_success + g2.treat_b_success
    total_b_total = g1.treat_b_total + g2.treat_b_total

    rate_a = total_a_success / total_a_total
    rate_b = total_b_success / total_b_total

    return {
        "subgroups": [g1, g2],
        "total_a_success": total_a_success,
        "total_a_total": total_a_total,
        "rate_a": rate_a,
        "total_b_success": total_b_success,
        "total_b_total": total_b_total,
        "rate_b": rate_b,
        "overall_winner": "Traitement B" if rate_b > rate_a else "Traitement A",
        "has_paradox": True
    }
