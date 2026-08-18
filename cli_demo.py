"""
cli_demo.py
Version console / terminal pour explorer rapidement les calculs et résultats
de tous les paradoxes mathématiques sans interface graphique.
"""

import sys
import os

# Compatibilité encodage console Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

import core.birthday as pm
import core.monty_hall as mh
import core.benford as bf
import core.two_children as tc
import core.simpson as sp


def print_banner(title: str):
    print("\n" + "=" * 75)
    print(f"  {title}")
    print("=" * 75)


def demo_birthday():
    print_banner("🎂 1. PARADOXE DES ANNIVERSAIRES (Paires & Triplets)")
    sizes = [25, 50, 70, 100, 200, 400]
    for n in sizes:
        p2 = pm.calculate_theoretical_prob_pair(n) * 100
        p3 = pm.calculate_theoretical_prob_triplet(n) * 100
        group = pm.generate_perfect_random_birthdays(n)
        analysis = pm.analyze_birthdays(group)
        print(f"• Groupe de {n:3d} pers. -> P(>=2) = {p2:6.2f}% | P(>=3) = {p3:6.2f}% | Collisions réelles : {analysis.total_colliding_dates} (Max: {analysis.max_shared_on_single_date} pers./jour)")


def demo_monty_hall():
    print_banner("🚪 2. PARADOXE DE MONTY HALL (Simulation de 10 000 parties)")
    res = mh.simulate_monty_hall(10000)
    print(f"• Stratégie 'Toujours Garder'  : {res['stay_rate']*100:.2f}% de victoires (Théorie: 33.33%)")
    print(f"• Stratégie 'Toujours Changer' : {res['switch_rate']*100:.2f}% de victoires (Théorie: 66.67%)")
    print("  -> Changer de porte DOUBLE les chances de remporter la voiture !")


def demo_benford():
    print_banner("🔢 3. LA LOI DE BENFORD (Loi du premier chiffre)")
    fibo_data = bf.generate_fibonacci_dataset(1000)
    res = bf.analyze_benford_distribution(fibo_data)
    print("• Analyse de la Suite de Fibonacci (1000 nombres) :")
    for d in range(1, 10):
        obs = res["frequencies"][d] * 100
        th = res["theory"][d] * 100
        print(f"   Chiffre {d} : {obs:5.1f}% (Théorie Benford: {th:5.1f}%)")
    print(f"• Diagnostic : {res['verdict']} (Chi2: {res['chi2']:.2f})")


def demo_two_children():
    print_banner("👶 4. PARADOXE DES DEUX ENFANTS (50 000 familles)")
    res = tc.simulate_two_children_paradox(50000)
    print(f"• 'Au moins un garçon'       : {res['s1_rate']*100:.2f}% ont 2 garçons (Théorie: 33.33% = 1/3)")
    print(f"• 'L'aîné est un garçon'     : {res['s2_rate']*100:.2f}% ont 2 garçons (Théorie: 50.00% = 1/2)")
    print(f"• 'Garçon né un mardi'       : {res['s3_rate']*100:.2f}% ont 2 garçons (Théorie: 48.15% = 13/27)")


def demo_simpson():
    print_banner("📊 5. PARADOXE DE SIMPSON (Inversion statistique)")
    data = sp.get_classic_simpson_example()
    g1, g2 = data["subgroups"]
    print(f"• Cas Légers : Traitement A = {g1.treat_a_rate*100:.1f}% vs Traitement B = {g1.treat_b_rate*100:.1f}% -> Victoire A")
    print(f"• Cas Graves : Traitement A = {g2.treat_a_rate*100:.1f}% vs Traitement B = {g2.treat_b_rate*100:.1f}% -> Victoire A")
    print(f"• TOTAL GLOBAL: Traitement A = {data['rate_a']*100:.1f}% vs Traitement B = {data['rate_b']*100:.1f}% -> Victoire B !?")
    print("  -> L'agrégation aveugle inverse la conclusion à cause du déséquilibre de gravité des cas !")


def main():
    print_banner("🔮 LABORATOIRE DES PARADOXES MATHÉMATIQUES (DÉMO CONSOLE)")
    demo_birthday()
    demo_monty_hall()
    demo_benford()
    demo_two_children()
    demo_simpson()
    print("\n" + "=" * 75)
    print("  Toutes les démonstrations sont terminées avec succès !")
    print("=" * 75 + "\n")


if __name__ == "__main__":
    main()
