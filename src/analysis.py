# src/analysis.py
import pandas as pd


# ── 1. Classements et vainqueurs ──────────────────────────────────────────────

def get_winners(standings: pd.DataFrame) -> pd.DataFrame:
    """Vainqueur de chaque édition (rank == 1)."""
    return (standings[standings['rank'] == 1]
            [['year', 'contestant', 'total_score', 'jury_score', 'televoting_score']]
            .sort_values('year'))


def wins_by_country(standings: pd.DataFrame) -> pd.DataFrame:
    """Nombre de victoires par pays."""
    return (standings[standings['rank'] == 1]
            .groupby('contestant')
            .size()
            .reset_index(name='wins')
            .sort_values('wins', ascending=False))


def total_points_by_country(standings: pd.DataFrame) -> pd.DataFrame:
    """Points totaux reçus toutes années confondues."""
    return (standings.groupby('contestant')
            .agg(
                total_points=('total_score', 'sum'),
                avg_score=('total_score', 'mean'),
                appearances=('year', 'count'),
                best_rank=('rank', 'min')
            )
            .reset_index()
            .sort_values('total_points', ascending=False))


def yearly_standings(standings: pd.DataFrame) -> pd.DataFrame:
    """Classement complet pour une visualisation temporelle."""
    return standings.sort_values(['year', 'rank'])


# ── 2. Analyse des votes ──────────────────────────────────────────────────────

def points_given_by_country(votes: pd.DataFrame) -> pd.DataFrame:
    """
    Points distribués par chaque pays votant.
    Distingue jury et télévote.
    """
    return (votes.groupby(['from_country', 'vote_type'])['points']
            .agg(['sum', 'count', 'mean'])
            .round(2)
            .reset_index()
            .rename(columns={'sum': 'total_given', 'count': 'nb_votes', 'mean': 'avg_points'})
            .sort_values('total_given', ascending=False))


def voting_pairs(votes: pd.DataFrame, vote_type: str = None) -> pd.DataFrame:
    """
    Matrice des votes entre pays.
    vote_type : 'jury', 'televote', ou None pour les deux combinés.
    """
    df = votes.copy()
    if vote_type:
        df = df[df['vote_type'] == vote_type]
    return (df.groupby(['from_country', 'to_country'])['points']
            .sum()
            .reset_index()
            .sort_values('points', ascending=False))


def top_voters_for(votes: pd.DataFrame, country: str, top_n: int = 10) -> pd.DataFrame:
    """Qui vote le plus pour un pays donné ?"""
    return (votes[votes['to_country'] == country]
            .groupby(['from_country', 'vote_type'])['points']
            .sum()
            .reset_index()
            .sort_values('points', ascending=False)
            .head(top_n))


def jury_vs_televote_comparison(standings: pd.DataFrame) -> pd.DataFrame:
    """
    Compare jury et télévote pour chaque pays.
    Identifie les pays favorisés par le jury vs le public.
    """
    df = standings.groupby('contestant').agg(
        total_jury=('jury_score', 'sum'),
        total_televote=('televoting_score', 'sum'),
        appearances=('year', 'count')
    ).reset_index()
    df['diff_jury_televote'] = df['total_jury'] - df['total_televote']
    df['jury_share_pct'] = (df['total_jury'] / (df['total_jury'] + df['total_televote']) * 100).round(1)
    return df.sort_values('diff_jury_televote', ascending=False)


# ── 3. Analyse régionale ──────────────────────────────────────────────────────

def regional_voting_bias(votes: pd.DataFrame, country_data: pd.DataFrame) -> pd.DataFrame:
    """
    Détecte les biais de vote régionaux.
    Un pays vote-t-il plus pour sa région que pour les autres ?
    """
    v = votes.merge(country_data.rename(columns={'country': 'from_country', 'region': 'from_region'}),
                    on='from_country', how='left')
    v = v.merge(country_data.rename(columns={'country': 'to_country', 'region': 'to_region'}),
                on='to_country', how='left')
    
    v['same_region'] = v['from_region'] == v['to_region']
    
    bias = v.groupby(['from_country', 'same_region'])['points'].mean().unstack(fill_value=0)
    bias.columns = ['avg_pts_other_region', 'avg_pts_same_region']
    bias['regional_bias'] = (bias['avg_pts_same_region'] - bias['avg_pts_other_region']).round(2)
    
    return bias.reset_index().sort_values('regional_bias', ascending=False)


# ── 4. Sondages en ligne ──────────────────────────────────────────────────────

def poll_vs_official(polls: pd.DataFrame, standings: pd.DataFrame) -> pd.DataFrame:
    """
    Compare les points officiels avec les points des sondages.
    Utile pour voir les chansons 'snobées' ou 'overrated'.
    """
    # Normalise les points du sondage (total par année)
    poll_totals = (polls.groupby(['year', 'contestant'])
                   ['my_eurovision_scoreboard_points']
                   .sum()
                   .reset_index())
    
    merged = poll_totals.merge(
        standings[['year', 'contestant', 'total_score', 'rank']],
        on=['year', 'contestant'],
        how='inner'
    )
    
    # Rang dans le sondage vs rang officiel
    merged['poll_rank'] = (merged.groupby('year')['my_eurovision_scoreboard_points']
                           .rank(ascending=False, method='min')
                           .astype(int))
    merged['rank_diff'] = merged['rank'] - merged['poll_rank']  # positif = sous-estimé par le vote
    
    return merged.sort_values('rank_diff', ascending=False)