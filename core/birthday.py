"""
core/birthday.py
Moteur de calculs et de tirage pour le Paradoxe des Anniversaires (Paires & Triplets).
Utilise un générateur cryptographique CSPRNG (module secrets) pour un aléatoire parfait.
"""

import math
import secrets
from dataclasses import dataclass
from typing import List, Dict, Tuple


FRENCH_MONTHS = [
    "", "Janvier", "Février", "Mars", "Avril", "Mai", "Juin",
    "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"
]

FRENCH_MONTHS_SHORT = [
    "", "Jan", "Fév", "Mar", "Avr", "Mai", "Juin",
    "Juil", "Août", "Sep", "Oct", "Nov", "Déc"
]

MONTH_DAYS = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

SAMPLE_NAMES = [
    "Alexandre", "Camille", "Thomas", "Léa", "Gabriel", "Emma", "Lucas", "Chloé",
    "Hugo", "Manon", "Arthur", "Sarah", "Jules", "Inès", "Louis", "Jade",
    "Raphaël", "Louise", "Paul", "Zoé", "Maxime", "Alice", "Théo", "Juliette",
    "Clément", "Eva", "Antoine", "Clara", "Victor", "Romane", "Nathan", "Anna",
    "Mathis", "Lola", "Enzo", "Elena", "Valentin", "Mila", "Simon", "Rose",
    "Baptiste", "Agathe", "Axel", "Lucie", "Robin", "Ambre", "Florian", "Margaux",
    "Quentin", "Roxane", "Adrien", "Célia", "Julien", "Victoire", "Gaspard", "Maya"
]


@dataclass
class Person:
    """Représente un individu avec un identifiant, un prénom et une date de naissance."""
    id: int
    name: str
    day_index: int  # Jour de l'année (0 à 364)
    day: int        # Jour du mois (1 à 31)
    month: int      # Mois (1 à 12)
    date_str: str   # Format "JJ/MM"
    date_text: str  # Format lisible "14 Juillet"

    def __str__(self):
        return f"#{self.id} {self.name} ({self.date_str})"


@dataclass
class CollisionGroup:
    """Représente un groupe de personnes partageant une même date de naissance."""
    date_str: str
    date_text: str
    day_index: int
    count: int
    persons: List[Person]

    @property
    def is_triplet_or_more(self) -> bool:
        return self.count >= 3

    @property
    def is_quadruplet_or_more(self) -> bool:
        return self.count >= 4


@dataclass
class BirthdayAnalysisResult:
    """Résultat complet de l'analyse statistique d'un groupe."""
    group_size: int
    total_unique_dates: int
    has_pair_collision: bool
    has_triplet_collision: bool
    max_shared_on_single_date: int
    total_colliding_dates: int
    total_persons_in_collisions: int
    pairs_count: int
    triplets_count: int
    quads_plus_count: int
    prob_theory_2: float
    prob_theory_3: float
    collisions: List[CollisionGroup]
    persons: List[Person]


def day_index_to_date(day_idx: int) -> Tuple[int, int, str, str]:
    """Convertit un index de jour (0 à 364) en (jour, mois, 'JJ/MM', '14 Juillet')."""
    day_idx = day_idx % 365
    cum = 0
    for m in range(1, 13):
        days_in_m = MONTH_DAYS[m]
        if cum + days_in_m > day_idx:
            d = (day_idx - cum) + 1
            date_str = f"{d:02d}/{m:02d}"
            date_text = f"{d} {FRENCH_MONTHS[m]}"
            return d, m, date_str, date_text
        cum += days_in_m
    return 31, 12, "31/12", "31 Décembre"


def generate_perfect_random_birthdays(count: int, days_in_year: int = 365) -> List[Person]:
    """
    Génère un groupe de personnes avec dates attribuées suivant un aléatoire
    parfait et uniforme grâce au module cryptographique matériel `secrets`.
    """
    persons: List[Person] = []
    num_names = len(SAMPLE_NAMES)
    
    for i in range(1, count + 1):
        day_idx = secrets.randbelow(days_in_year)
        d, m, date_str, date_text = day_index_to_date(day_idx)
        name = f"{SAMPLE_NAMES[(i - 1) % num_names]} #{i}"
        persons.append(Person(
            id=i,
            name=name,
            day_index=day_idx,
            day=d,
            month=m,
            date_str=date_str,
            date_text=date_text
        ))
    return persons


def calculate_theoretical_prob_pair(n: int, days: int = 365) -> float:
    """
    Calcule la probabilité théorique exacte d'au moins 1 paire partagée :
    P(>= 2) = 1 - produit_{k=0}^{n-1} (1 - k/365)
    """
    if n <= 1:
        return 0.0
    if n > days:
        return 1.0
    
    p_all_distinct = 1.0
    for k in range(n):
        p_all_distinct *= (days - k) / days
    
    return max(0.0, min(1.0, 1.0 - p_all_distinct))


def calculate_theoretical_prob_triplet(n: int, days: int = 365) -> float:
    """
    Calcule la probabilité théorique exacte d'au moins 1 triplet partagé :
    P(>= 3) = 1 - P(max_{j} X_j <= 2)
    """
    if n <= 2:
        return 0.0
    if n > 2 * days:
        return 1.0
    
    fact_n = math.factorial(n)
    total_favorable_ways = 0
    max_k = min(n // 2, days)
    
    for k in range(max_k + 1):
        num_distinct_days = n - k
        if num_distinct_days > days:
            continue
        
        # Partition des personnes et choix des jours
        ways_people = fact_n // ((2 ** k) * math.factorial(k) * math.factorial(n - 2 * k))
        ways_days = 1
        for j in range(num_distinct_days):
            ways_days *= (days - j)
            
        total_favorable_ways += ways_people * ways_days
    
    p_max_2 = total_favorable_ways / (days ** n)
    return max(0.0, min(1.0, 1.0 - p_max_2))


def analyze_birthdays(persons: List[Person], days: int = 365) -> BirthdayAnalysisResult:
    """Analyse complète des collisions et du calcul probabiliste."""
    n = len(persons)
    date_map: Dict[str, List[Person]] = {}
    
    for p in persons:
        date_map.setdefault(p.date_str, []).append(p)
    
    collisions: List[CollisionGroup] = []
    pairs_count = 0
    triplets_count = 0
    quads_plus_count = 0
    total_persons_in_collisions = 0
    max_shared = 0
    
    for date_str, group in date_map.items():
        cnt = len(group)
        if cnt > max_shared:
            max_shared = cnt
        if cnt >= 2:
            first = group[0]
            col = CollisionGroup(
                date_str=date_str,
                date_text=first.date_text,
                day_index=first.day_index,
                count=cnt,
                persons=group
            )
            collisions.append(col)
            total_persons_in_collisions += cnt
            if cnt == 2:
                pairs_count += 1
            elif cnt == 3:
                triplets_count += 1
            else:
                quads_plus_count += 1

    # Trier par taille décroissante de collision, puis par ordre chronologique
    collisions.sort(key=lambda c: (-c.count, c.day_index))
    
    return BirthdayAnalysisResult(
        group_size=n,
        total_unique_dates=len(date_map),
        has_pair_collision=len(collisions) > 0,
        has_triplet_collision=any(c.count >= 3 for c in collisions),
        max_shared_on_single_date=max_shared,
        total_colliding_dates=len(collisions),
        total_persons_in_collisions=total_persons_in_collisions,
        pairs_count=pairs_count,
        triplets_count=triplets_count,
        quads_plus_count=quads_plus_count,
        prob_theory_2=calculate_theoretical_prob_pair(n, days),
        prob_theory_3=calculate_theoretical_prob_triplet(n, days),
        collisions=collisions,
        persons=persons
    )


def run_monte_carlo_simulation(group_size: int, trials: int = 2000, days: int = 365) -> Dict:
    """Exécute une simulation empirique Monte-Carlo rapide."""
    pair_successes = 0
    triplet_successes = 0
    collision_counts_distribution = {}
    
    for _ in range(trials):
        dates = [secrets.randbelow(days) for _ in range(group_size)]
        counts = {}
        for d in dates:
            counts[d] = counts.get(d, 0) + 1
        
        max_c = max(counts.values()) if counts else 0
        num_cols = sum(1 for c in counts.values() if c >= 2)
        collision_counts_distribution[num_cols] = collision_counts_distribution.get(num_cols, 0) + 1
        
        if max_c >= 2:
            pair_successes += 1
        if max_c >= 3:
            triplet_successes += 1
            
    p2_empirical = pair_successes / trials
    p3_empirical = triplet_successes / trials
    p2_theory = calculate_theoretical_prob_pair(group_size, days)
    p3_theory = calculate_theoretical_prob_triplet(group_size, days)
    
    return {
        "group_size": group_size,
        "trials": trials,
        "pair_successes": pair_successes,
        "triplet_successes": triplet_successes,
        "p2_empirical": p2_empirical,
        "p3_empirical": p3_empirical,
        "p2_theory": p2_theory,
        "p3_theory": p3_theory,
        "p2_diff": abs(p2_empirical - p2_theory),
        "p3_diff": abs(p3_empirical - p3_theory),
        "distribution": collision_counts_distribution
    }
