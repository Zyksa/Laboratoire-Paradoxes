"""
core/benford.py
Moteur de calcul et d'analyse pour la Loi de Benford (Loi du premier chiffre).
Permet de tester différents jeux de données mathématiques, réels et artificiels.
"""

import math
import secrets
from typing import List, Dict, Tuple


# Probabilités théoriques selon la formule P(d) = log10(1 + 1/d)
BENFORD_THEORY = {
    d: math.log10(1.0 + 1.0 / d) for d in range(1, 10)
}


def get_first_digit(n: float) -> int:
    """Extrait le premier chiffre significatif (non nul) d'un nombre positif."""
    if n <= 0:
        return 0
    s = f"{n:.10e}"  # Notation scientifique ex: '1.234e+05'
    first_char = s[0]
    return int(first_char) if first_char.isdigit() and first_char != '0' else 0


def generate_fibonacci_dataset(count: int = 1000) -> List[float]:
    """Génère la suite de Fibonacci (suit parfaitement la loi de Benford)."""
    data = []
    a, b = 1, 1
    for _ in range(count):
        data.append(float(a))
        a, b = b, a + b
    return data


def generate_powers_of_two_dataset(count: int = 1000) -> List[float]:
    """Génère les puissances de 2 (2^1 à 2^count, suit parfaitement Benford)."""
    return [float(2 ** i) for i in range(1, count + 1)]


def generate_city_populations_dataset(count: int = 2000) -> List[float]:
    """Génère des données de populations de villes suivant une distribution log-normale."""
    data = []
    for _ in range(count):
        # Distribution log-normale réaliste de populations
        pop = math.exp(secrets.SystemRandom().gauss(10.5, 1.8))
        if pop >= 50:
            data.append(pop)
    return data


def generate_financial_invoices_dataset(count: int = 2500) -> List[float]:
    """Génère un livre de comptes / factures d'entreprise naturelles."""
    data = []
    for _ in range(count):
        # Modèle de montants de transactions financières
        amount = math.exp(secrets.SystemRandom().gauss(6.0, 1.5)) + secrets.SystemRandom().uniform(10, 500)
        data.append(amount)
    return data


def generate_uniform_fake_dataset(count: int = 2000) -> List[float]:
    """Génère des nombres artificiels uniformes (viole la loi de Benford, détection de fraude)."""
    return [secrets.SystemRandom().uniform(100, 99999) for _ in range(count)]


def analyze_benford_distribution(numbers: List[float]) -> Dict:
    """
    Analyse la distribution du premier chiffre et compare avec la Loi de Benford.
    Calcule le test d'adéquation du Chi-carré (Chi2).
    """
    counts = {d: 0 for d in range(1, 10)}
    total_valid = 0

    for val in numbers:
        d = get_first_digit(val)
        if 1 <= d <= 9:
            counts[d] += 1
            total_valid += 1

    if total_valid == 0:
        return {}

    frequencies = {d: counts[d] / total_valid for d in range(1, 10)}
    
    # Calcul du Chi-carré : sum ( (O_i - E_i)^2 / E_i )
    chi2_stat = 0.0
    for d in range(1, 10):
        expected_count = total_valid * BENFORD_THEORY[d]
        observed_count = counts[d]
        chi2_stat += ((observed_count - expected_count) ** 2) / expected_count

    # Seuil critique Chi2 à 8 degrés de liberté (p=0.05 : 15.51, p=0.01 : 20.09)
    is_conforming = chi2_stat < 20.09

    return {
        "total_samples": total_valid,
        "counts": counts,
        "frequencies": frequencies,
        "theory": BENFORD_THEORY,
        "chi2": chi2_stat,
        "is_conforming": is_conforming,
        "verdict": "✅ Conforme (Données naturelles)" if is_conforming else "⚠️ Non conforme (Données artificielles ou manipulées)"
    }
