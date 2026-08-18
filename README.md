# 🔮 Laboratoire des Paradoxes Mathématiques & Probabilistes

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![GUI](https://img.shields.io/badge/GUI-Tkinter-cyan.svg)]()
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Standard%20Library-brightgreen.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Une application graphique moderne en Python pour explorer, visualiser et comprendre de manière interactive **5 grands paradoxes mathématiques et statistiques** qui défient l'intuition humaine.

---

## 🧭 Le Hub d'Accueil des Paradoxes

Au lancement de l'application, un menu d'accueil interactif vous permet de choisir quel paradoxe vous souhaitez explorer :

1. 🎂 **Le Paradoxe des Anniversaires** *(Paires, Triplets & Aléatoire Parfait CSPRNG)*
2. 🚪 **Le Paradoxe de Monty Hall** *(Le Jeu des 3 Portes : Garder vs Changer)*
3. 🔢 **La Loi de Benford** *(Le Mystère du Premier Chiffre & Détection de Fraude)*
4. 👶 **Le Paradoxe des Deux Enfants** *(L'Impact Contre-Intuitif de l'Information)*
5. 📊 **Le Paradoxe de Simpson** *(L'Inversion Statistique par Variables Cachées)*

*Un bouton **« 🏠 Hub des Paradoxes »** présent dans chaque simulateur vous permet de revenir au menu principal à tout moment.*

---

## 🧠 Explications des Paradoxes & Mathématiques Simplifiées

---

### 1. 🎂 Le Paradoxe des Anniversaires *(Birthday Paradox)*

* **L'énigme :** Combien de personnes faut-il réunir pour avoir au moins 50 % de chance que deux d'entre elles partagent le même jour d'anniversaire ?
* **L'illusion :** Notre cerveau pense spontanément à la moitié de l'année ($\approx 180$ personnes) car nous nous comparons nous-même aux autres.
* **La réalité mathématique :** Il suffit de **23 personnes** ! (et 88 personnes pour un triplet).
* **Pourquoi ?** Dans un groupe de $n$ personnes, on compare **toutes les paires possibles**, soit $\frac{n(n-1)}{2}$ combinaisons. Pour 23 personnes, il y a déjà **253 paires** testées. La probabilité d'une collision dépasse $50\,\%$ car on calcule l'événement inverse :
  $$P(\ge 2) = 1 - \left( \frac{365}{365} \times \frac{364}{365} \times \dots \times \frac{365-n+1}{365} \right)$$

---

### 2. 🚪 Le Paradoxe de Monty Hall *(Le Jeu des 3 Portes)*

* **L'énigme :** Une voiture 🚗 est cachée derrière l'une des 3 portes (les 2 autres cachent des chèvres 🐐). Vous choisissez la Porte 1. L'animateur ouvre la Porte 3 (une chèvre). Doit-on **garder** la Porte 1 ou **changer** pour la Porte 2 ?
* **L'illusion :** Il reste deux portes fermées, on pense que c'est du $50/50$.
* **La réalité mathématique :** **Changer de porte DOUBLE vos chances de gagner ($66,7\,\%$ contre $33,3\,\%$)** !
* **Pourquoi ?** Votre 1er choix avait $1/3$ de chance d'être bon et $2/3$ d'être une chèvre. Comme l'animateur est obligé d'éliminer une chèvre, les $2/3$ de probabilité basculent intégralement sur l'autre porte restante.

---

### 3. 🔢 La Loi de Benford *(Le Mystère du Premier Chiffre)*

* **L'énigme :** Si vous prenez des données réelles (populations de villes, cours de bourse, factures d'entreprises, suite de Fibonacci), quel est le premier chiffre le plus fréquent ?
* **L'illusion :** On s'attend à ce que chaque chiffre de 1 à 9 apparaisse de façon égale ($\approx 11,1\,\%$ chacun).
* **La réalité mathématique :** Le chiffre **`1`** commence **$30,1\,\%$** des nombres, tandis que le **`9`** ne commence que **$4,6\,\%$** des nombres !
* **La formule :**
  $$P(d) = \log_{10}\left(1 + \frac{1}{d}\right)$$
* **Application :** Si un fraudeur invente de fausses factures avec des chiffres uniformes, la loi de Benford est rompue et le test du Chi-carré ($\chi^2$) détecte automatiquement la falsification.

---

### 4. 👶 Le Paradoxe des Deux Enfants *(Boy or Girl Paradox)*

* **L'énigme :** Une famille a 2 enfants. Vous apprenez qu'**au moins l'un d'eux est un garçon**. Quelle est la probabilité que les **deux** soient des garçons ?
* **L'illusion :** On pense immédiatement à $50\,\%$ (1 chance sur 2).
* **La réalité mathématique :** La probabilité est de **$1/3$ ($33,3\,\%$)** !
* **Pourquoi ?** L'univers des familles possibles est $\{ (G,G), (G,F), (F,G), (F,F) \}$. La condition élimine $(F,F)$. Il reste 3 cas possibles, dont un seul $(G,G)$ avec deux garçons.
* **Variante surprenante :** Si on vous dit *"L'un est un garçon **né un mardi**"*, la probabilité remonte mathématiquement à **$13/27 \approx 48,15\,\%$** !

---

### 5. 📊 Le Paradoxe de Simpson *(L'Inversion Statistique)*

* **L'énigme :** Un Traitement médical A peut-il être meilleur que le Traitement B chez les cas légers, meilleur chez les cas graves, mais **moins efficace au total global** ?
* **La réalité mathématique :** **OUI !**
* **Pourquoi ?** À cause d'un déséquilibre de gravité (variable confondante). Si le Traitement A est administré en majorité aux cas très graves ($75\,\%$ de son échantillon), son taux global sera tiré vers le bas par rapport au Traitement B administré en majorité aux cas bénins.

---

## 🚀 Installation & Lancement

Le projet fonctionne **sans aucune bibliothèque externe à installer** (zéro `pip install`, utilise uniquement la bibliothèque standard de Python 3.8+).

### 🖥️ Sous Windows
Double-cliquez simplement sur :
```bat
lancer_app.bat
```
*(ou lancez `python main.py` dans votre terminal)*

### 🐧 Sous Linux / 🍎 macOS
```bash
python3 main.py
```

### ⚡ Version Démo Console (sans interface graphique)
Pour tester rapidement tous les calculs dans votre terminal :
```bash
python cli_demo.py
```

---

## 📁 Architecture Modulaire du Code

```text
anniv_algo/
├── main.py                  # Point d'entrée principal & Routeur dynamique
├── theme.py                 # Design system unifié (Dark Slate) & Défilement fluide
├── lancer_app.bat           # Lanceur Windows en un clic
├── requirements.txt         # Bibliothèque standard Python (0 dépendance)
├── LICENSE                  # Licence MIT
├── .gitignore               # Fichiers exclus
├── README.md                # Documentation pédagogique
│
├── core/                    # Moteurs de calculs probabilistes purs
│   ├── birthday.py          # Formules combinatoires paires & triplets, CSPRNG
│   ├── monty_hall.py        # Logique de jeu & simulation Monte-Carlo
│   ├── benford.py           # Distribution logarithmique & test du Chi-carré
│   ├── two_children.py      # Probabilités conditionnelles & espaces d'états
│   └── simpson.py           # Modélisation des variables confondantes
│
└── views/                   # Interfaces graphiques interactives Tkinter
    ├── hub_view.py          # Écran d'accueil avec sélection des paradoxes
    ├── birthday_view.py     # Vue complète Anniversaires (Cartes, Heatmap, Courbes)
    ├── monty_hall_view.py   # Vue interactive des 3 portes & scores
    ├── benford_view.py      # Vue histogrammes Benford & détection de fraudes
    ├── two_children_view.py # Vue des scénarios familiaux
    └── simpson_view.py      # Vue comparative clinique de Simpson
```

---

## 📜 Licence

Ce projet est sous licence libre **MIT** - voir le fichier [LICENSE](LICENSE) pour plus de détails.
