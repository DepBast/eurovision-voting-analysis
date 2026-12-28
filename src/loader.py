# src/loader.py
import pandas as pd
import os
import glob
import chardet

DATA_PATH = "data/raw/"

YEARS = [2016, 2017, 2018, 2019, 2021, 2022, 2023]  # pas de 2020 (COVID)

def _read_csv(filepath: str) -> pd.DataFrame:
    """Lit un CSV en détectant automatiquement l'encodage."""
    with open(filepath, 'rb') as f:
        enc = chardet.detect(f.read())['encoding']
    return pd.read_csv(filepath, encoding=enc)


def load_contest_data() -> pd.DataFrame:
    """Infos générales par édition : hôte, date, nb de pays."""
    df = _read_csv(DATA_PATH + "contest_data.csv")
    df['year'] = df['year'].astype(int)
    df['date'] = pd.to_datetime(df['date'], dayfirst=True)
    return df


def load_country_data() -> pd.DataFrame:
    """Pays + région géographique."""
    return _read_csv(DATA_PATH + "country_data.csv")


def load_song_data() -> pd.DataFrame:
    """Données des chansons et artistes."""
    df = _read_csv(DATA_PATH + "song_data.csv")
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
    return df


def _wide_to_long(df: pd.DataFrame, year: int, vote_type: str) -> pd.DataFrame:
    """
    Transforme le format wide (un pays par colonne) en format long.
    
    Format wide :
        Contestant | Total score | France | Spain | ...
        Belgium    |     181     |   NaN  |  5.0  | ...
    
    Format long (résultat) :
        year | contestant | to_country | from_country | points | vote_type
    """
    # Les 4 premières colonnes sont des métadonnées, le reste = pays votants
    meta_cols = ['Contestant', 'Total score', 'Jury score', 'Televoting score']
    country_cols = [c for c in df.columns if c not in meta_cols]
    
    # Passage en format long
    long = df.melt(
        id_vars=['Contestant', 'Total score', 'Jury score', 'Televoting score'],
        value_vars=country_cols,
        var_name='from_country',
        value_name='points'
    )
    
    # Nettoyage
    long = long.dropna(subset=['points'])           # supprime les NaN (pas de vote)
    long['points'] = long['points'].astype(int)
    long = long.rename(columns={'Contestant': 'to_country'})
    long['year'] = year
    long['vote_type'] = vote_type
    
    return long[['year', 'vote_type', 'from_country', 'to_country', 'points',
                 'Total score', 'Jury score', 'Televoting score']]


def load_votes(years: list = YEARS) -> pd.DataFrame:
    """
    Charge et combine tous les fichiers jury + télévote en un seul DataFrame long.
    
    Retourne :
        year | vote_type | from_country | to_country | points | ...
    """
    frames = []
    for year in years:
        for vote_type in ['jury', 'televote']:
            path = f"{DATA_PATH}{year}_{vote_type}_results.csv"
            if not os.path.exists(path):
                print(f"⚠️  Fichier manquant : {path}")
                continue
            df = _read_csv(path)
            long = _wide_to_long(df, year=year, vote_type=vote_type)
            frames.append(long)
            print(f"✅ {year} {vote_type} → {len(long)} votes chargés")
    
    votes = pd.concat(frames, ignore_index=True)
    print(f"\n📊 Total votes : {len(votes)} lignes")
    return votes


def load_poll_results(years: list = YEARS) -> pd.DataFrame:
    """
    Charge et combine tous les sondages en ligne.
    
    Retourne :
        year | contestant | my_eurovision_scoreboard_points | ...
    """
    frames = []
    for year in years:
        path = f"{DATA_PATH}{year}_poll_results.csv"
        if not os.path.exists(path):
            continue
        df = _read_csv(path)
        df['year'] = year
        frames.append(df)
    
    polls = pd.concat(frames, ignore_index=True)
    polls.columns = polls.columns.str.strip().str.lower().str.replace(' ', '_')
    return polls


def load_standings(years: list = YEARS) -> pd.DataFrame:
    """
    Extrait les classements finaux depuis les fichiers jury (même info dans jury et télévote).
    
    Retourne :
        year | contestant | total_score | jury_score | televoting_score
    """
    frames = []
    for year in years:
        path = f"{DATA_PATH}{year}_jury_results.csv"
        if not os.path.exists(path):
            continue
        df = _read_csv(path)
        standings = df[['Contestant', 'Total score', 'Jury score', 'Televoting score']].copy()
        standings['year'] = year
        standings.columns = ['contestant', 'total_score', 'jury_score', 
                              'televoting_score', 'year']
        standings = standings.sort_values('total_score', ascending=False)
        standings['rank'] = standings['total_score'].rank(ascending=False, method='min').astype(int)
        frames.append(standings)
    
    return pd.concat(frames, ignore_index=True)