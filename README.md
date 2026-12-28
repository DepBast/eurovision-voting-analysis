# Eurovision · Chansons et votes entre pays

**Bastien Ferrari · Projet personnel commencé en 2025 · Python, pandas, Plotly**

Quelle chanson a obtenu le plus de points en finale ? À quel pays Malte attribue-t-elle le plus de points ? Pour répondre à ces questions, je rapproche les résultats de chaque finale des titres interprétés et je sépare les votes des jurys de ceux du public.

![Scores des chansons et flux de votes entre pays](docs/preview.png)

## Résultats sur sept finales

Entre 2016 et 2023, hors 2020, les fichiers recensent **181 chansons finalistes** représentant **42 pays** et **5 690 attributions de points**.

| Chanson | Interprète | Pays | Année | Points |
|---|---|---|---:|---:|
| Amar pelos dois | Salvador Sobral | Portugal | 2017 | 758 |
| Stefania | Kalush Orchestra | Ukraine | 2022 | 631 |
| Beautiful Mess | Kristian Kostov | Bulgarie | 2017 | 615 |

Le plus gros cumul va de **Malte vers l’Italie** (136 points), devant la Grèce vers Chypre (132). Le sens du vote compte. Les points attribués par l’Italie à Malte figurent sur une autre ligne.

[Explorer les chansons](docs/songs.csv) · [Explorer les votes cumulés](docs/votes.csv)

## Méthode

- [Préparation](src/loader.py) — transformation des matrices annuelles en lignes par année, type de vote, pays votant, bénéficiaire et points attribués.
- [Rapprochement](main.py) — jointure sur l’année et le pays finaliste pour retrouver l’artiste et le titre de chaque chanson. Chaque résultat de finale est compté une seule fois.
- [Analyse](src/analysis.py) — agrégation des couples de pays, comparaison jury et télévote, rapprochement avec les sondages. La fonction `voting_pairs` accepte les filtres `jury` et `televote`.

Les cumuls dépendent du nombre de finales auxquelles chaque pays a participé. Ils ne suffisent pas à démontrer une préférence systématique. Le tableau complet permet d’examiner les couples absents de la carte thermique limitée à vingt pays.

Les [CSV](data/raw) proviennent de l’archive du projet. Leur source initiale et leur licence de redistribution restent à confirmer avant diffusion publique.

## Exécution locale

Depuis la racine du dépôt, avec Python 3.12 et PowerShell sous Windows, créer un environnement isolé et lancer l’analyse.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe -m unittest
```

Sous macOS ou Linux, utiliser `python3` pour créer l’environnement et `.venv/bin/python` pour les trois commandes suivantes.

Ouvrir `outputs/dashboard.html` dans un navigateur. Les fichiers CSV générés se trouvent dans le même dossier. Les instantanés de `docs/` restent inchangés.
