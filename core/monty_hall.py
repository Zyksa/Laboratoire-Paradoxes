"""
core/monty_hall.py
Moteur de calculs et de simulation pour le Paradoxe de Monty Hall.
Fournit la logique du jeu pas à pas et la simulation statistique Monte-Carlo.
"""

import secrets
from dataclasses import dataclass
from typing import List, Tuple, Dict, Optional


@dataclass
class MontyHallGameState:
    """État complet d'une partie interactive de Monty Hall."""
    num_doors: int = 3
    car_door: int = 0
    player_initial_choice: Optional[int] = None
    host_opened_door: Optional[int] = None
    player_final_choice: Optional[int] = None
    switched: bool = False
    won: bool = False
    step: str = "CHOICE"  # "CHOICE", "REVEAL", "FINAL", "RESULT"


def start_new_game(num_doors: int = 3) -> MontyHallGameState:
    """Initialise une nouvelle partie avec placement aléatoire de la voiture."""
    car_door = secrets.randbelow(num_doors)
    return MontyHallGameState(
        num_doors=num_doors,
        car_door=car_door,
        step="CHOICE"
    )


def player_selects_door(game: MontyHallGameState, door_idx: int) -> MontyHallGameState:
    """
    Étape 1 : Le joueur choisit une porte initiale.
    L'animateur révèle alors une porte contenant une chèvre.
    """
    game.player_initial_choice = door_idx
    
    # L'animateur choisit une porte qui n'est ni le choix du joueur, ni la voiture
    possible_doors = [
        d for d in range(game.num_doors)
        if d != door_idx and d != game.car_door
    ]
    
    # Choix aléatoire de l'animateur parmi les chèvres possibles
    host_door = secrets.choice(possible_doors)
    game.host_opened_door = host_door
    game.step = "DECISION"
    return game


def player_final_decision(game: MontyHallGameState, switch: bool) -> MontyHallGameState:
    """
    Étape 2 : Le joueur décide de garder sa porte ou de changer.
    """
    game.switched = switch
    
    if switch:
        # Trouver la porte restante non ouverte par l'animateur et différente du 1er choix
        remaining = [
            d for d in range(game.num_doors)
            if d != game.player_initial_choice and d != game.host_opened_door
        ]
        game.player_final_choice = remaining[0] if remaining else game.player_initial_choice
    else:
        game.player_final_choice = game.player_initial_choice

    game.won = (game.player_final_choice == game.car_door)
    game.step = "RESULT"
    return game


def simulate_monty_hall(trials: int = 10000, num_doors: int = 3) -> Dict:
    """
    Simule `trials` parties indépendantes pour comparer empiriquement
    la stratégie 'Toujours Garder' vs 'Toujours Changer'.
    """
    stay_wins = 0
    switch_wins = 0
    
    for _ in range(trials):
        car = secrets.randbelow(num_doors)
        initial_choice = secrets.randbelow(num_doors)
        
        # Stratégie Garder : gagne si et seulement si le 1er choix était la voiture
        if initial_choice == car:
            stay_wins += 1
        else:
            # Stratégie Changer : si le 1er choix était une chèvre, la porte restante contient la voiture
            switch_wins += 1

    stay_rate = stay_wins / trials
    switch_rate = switch_wins / trials
    
    theory_stay = 1.0 / num_doors
    theory_switch = (num_doors - 1) / num_doors

    return {
        "trials": trials,
        "num_doors": num_doors,
        "stay_wins": stay_wins,
        "stay_rate": stay_rate,
        "theory_stay": theory_stay,
        "switch_wins": switch_wins,
        "switch_rate": switch_rate,
        "theory_switch": theory_switch,
        "difference": switch_rate - stay_rate
    }
