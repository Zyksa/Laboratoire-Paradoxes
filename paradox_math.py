"""
paradox_math.py
Module de compatibilité ascendante qui réexporte le moteur core.birthday.
"""

from core.birthday import (
    Person,
    CollisionGroup,
    BirthdayAnalysisResult as AnalysisResult,
    FRENCH_MONTHS,
    FRENCH_MONTHS_SHORT,
    MONTH_DAYS,
    SAMPLE_NAMES,
    day_index_to_date,
    generate_perfect_random_birthdays,
    calculate_theoretical_prob_pair,
    calculate_theoretical_prob_triplet,
    analyze_birthdays,
    run_monte_carlo_simulation,
)
