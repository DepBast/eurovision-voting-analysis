# src/visualizations.py
from plotly.offline import get_plotlyjs
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import os

os.makedirs("outputs", exist_ok=True)

ESC_BLUE   = '#003399'
ESC_YELLOW = '#FFCC00'
ESC_RED    = '#E63946'
ESC_GREEN  = '#2DC653'
ESC_PURPLE = '#8338EC'
ESC_PALETTE = [ESC_BLUE, ESC_RED, ESC_GREEN, ESC_YELLOW, ESC_PURPLE,
               '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']


def _fig_to_html(fig, config=None) -> str:
    """Convertit une figure Plotly en HTML embarquable (sans <html>/<body>)."""
    if config is None:
        config = {'displayModeBar': True, 'responsive': True}
    return fig.to_html(full_html=False, include_plotlyjs=False, config=config)


# ── Graphiques individuels ────────────────────────────────────────────────────

def fig_winners_table(winners: pd.DataFrame) -> go.Figure:
    """Tableau des vainqueurs."""
    fig = go.Figure(data=[go.Table(
        header=dict(
            values=['<b>Année</b>', '<b>Pays vainqueur</b>',
                    '<b>Score total</b>', '<b>Jury</b>', '<b>Télévote</b>'],
            fill_color=ESC_BLUE, font=dict(color='white', size=13),
            align='center', height=36
        ),
        cells=dict(
            values=[
                winners['year'], winners['contestant'],
                winners['total_score'], winners['jury_score'],
                winners['televoting_score']
            ],
            fill_color=[['#f0f4ff' if i % 2 == 0 else 'white'
                          for i in range(len(winners))]],
            font=dict(size=12), align='center', height=30
        )
    )])
    fig.update_layout(title='🏆 Vainqueurs par édition', margin=dict(t=50, b=10))
    return fig


def fig_wins_by_country(wins_df: pd.DataFrame) -> go.Figure:
    """Barplot des victoires par pays."""
    fig = go.Figure(go.Bar(
        x=wins_df['contestant'], y=wins_df['wins'],
        marker_color=ESC_BLUE, marker_line_color=ESC_YELLOW,
        marker_line_width=1.5, text=wins_df['wins'], textposition='outside'
    ))
    fig.update_layout(
        title='🥇 Victoires par pays (2016–2023)',
        xaxis_title='Pays', yaxis_title='Victoires',
        plot_bgcolor='#f9f9fc', yaxis=dict(tickformat='d', dtick=1)
    )
    return fig


def fig_total_points(points_df: pd.DataFrame, top_n=20) -> go.Figure:
    """Barplot horizontal : points totaux."""
    data = points_df.head(top_n).sort_values('total_points')
    fig = go.Figure(go.Bar(
        x=data['total_points'], y=data['contestant'],
        orientation='h',
        marker=dict(
            color=data['total_points'],
            colorscale=[[0, '#bdd7ff'], [1, ESC_BLUE]],
            showscale=False
        ),
        text=data['total_points'], textposition='outside'
    ))
    fig.update_layout(
        title=f'📊 Points totaux reçus — Top {top_n}',
        xaxis_title='Points totaux', yaxis_title='',
        plot_bgcolor='#f9f9fc', height=580
    )
    return fig


def fig_score_evolution(standings: pd.DataFrame, countries: list) -> go.Figure:
    """Évolution des scores dans le temps."""
    fig = go.Figure()
    for i, country in enumerate(countries):
        data = standings[standings['contestant'] == country].sort_values('year')
        if data.empty:
            continue
        color = ESC_PALETTE[i % len(ESC_PALETTE)]
        fig.add_trace(go.Scatter(
            x=data['year'], y=data['total_score'],
            mode='lines+markers', name=country,
            line=dict(color=color, width=2.5),
            marker=dict(size=8, color=color, line=dict(color='white', width=1.5)),
            hovertemplate=f'<b>{country}</b><br>%{{x}} : %{{y}} pts<extra></extra>'
        ))
    fig.update_layout(
        title='📈 Évolution des scores par pays',
        xaxis_title='Année', yaxis_title='Score total',
        xaxis=dict(tickvals=sorted(standings['year'].unique())),
        plot_bgcolor='#f9f9fc', hovermode='x unified',
        legend=dict(orientation='h', yanchor='bottom', y=1.02)
    )
    return fig


def fig_jury_vs_televote(jt_df: pd.DataFrame, top_n=20) -> go.Figure:
    """Graphique divergent jury vs télévote."""
    data = jt_df.copy()
    top_jury = data.nlargest(top_n // 2, 'diff_jury_televote')
    top_tv   = data.nsmallest(top_n // 2, 'diff_jury_televote')
    data = pd.concat([top_jury, top_tv]).sort_values('diff_jury_televote')

    colors = [ESC_BLUE if v > 0 else ESC_RED for v in data['diff_jury_televote']]
    fig = go.Figure(go.Bar(
        x=data['diff_jury_televote'], y=data['contestant'],
        orientation='h', marker_color=colors,
        text=[f"{v:+.0f}" for v in data['diff_jury_televote']],
        textposition='outside',
        hovertemplate='<b>%{y}</b><br>Diff : %{x:.0f}<extra></extra>'
    ))
    fig.add_vline(x=0, line_width=1.5, line_color='black')
    fig.update_layout(
        title='⚖️ Jury vs Télévote<br><sup>Bleu = favorisé par jury | Rouge = favorisé par public</sup>',
        xaxis_title='Différence totale (jury − télévote)',
        plot_bgcolor='#f9f9fc', height=550
    )
    return fig


def fig_voting_heatmap(pairs_df: pd.DataFrame, top_n=20) -> go.Figure:
    """Heatmap des votes entre pays."""
    top_countries = (pairs_df.groupby('to_country')['points']
                     .sum().nlargest(top_n).index.tolist())
    filtered = pairs_df[pairs_df['to_country'].isin(top_countries) &
                        pairs_df['from_country'].isin(top_countries)]
    pivot = (filtered.pivot_table(index='from_country', columns='to_country',
                                   values='points', aggfunc='sum', fill_value=0))

    fig = go.Figure(go.Heatmap(
        z=pivot.values, x=pivot.columns.tolist(), y=pivot.index.tolist(),
        colorscale=[[0, '#fff8e1'], [0.5, '#ffb300'], [1, '#b71c1c']],
        hoverongaps=False,
        hovertemplate='De <b>%{y}</b> → <b>%{x}</b><br>%{z} pts<extra></extra>'
    ))
    fig.update_layout(
        title=f'🗳️ Votes entre pays — Top {top_n} (jury + télévote)',
        xaxis_title='Pays destinataire', yaxis_title='Pays votant',
        height=620,
        xaxis=dict(tickangle=45, tickfont=dict(size=10)),
        yaxis=dict(tickfont=dict(size=10))
    )
    return fig


def fig_regional_bias(bias_df: pd.DataFrame, top_n=20) -> go.Figure:
    """Biais de vote régional."""
    data = bias_df.head(top_n).sort_values('regional_bias')
    colors = [ESC_GREEN if v > 0 else ESC_RED for v in data['regional_bias']]
    fig = go.Figure(go.Bar(
        x=data['regional_bias'], y=data['from_country'],
        orientation='h', marker_color=colors,
        text=[f"{v:+.2f}" for v in data['regional_bias']],
        textposition='outside'
    ))
    fig.add_vline(x=0, line_width=1.5, line_color='black')
    fig.update_layout(
        title='🌍 Biais de vote régional<br><sup>Vert = vote plus pour sa région | Rouge = vote plus pour d\'autres régions</sup>',
        xaxis_title='Différence pts moyens (même région − autres régions)',
        plot_bgcolor='#f9f9fc', height=550
    )
    return fig


def fig_poll_scatter(poll_df: pd.DataFrame) -> go.Figure:
    """Scatter : rang sondage vs rang officiel."""
    fig = go.Figure()
    years = sorted(poll_df['year'].unique())
    for i, year in enumerate(years):
        d = poll_df[poll_df['year'] == year]
        fig.add_trace(go.Scatter(
            x=d['poll_rank'], y=d['rank'],
            mode='markers+text', name=str(year),
            text=d['contestant'], textposition='top center',
            textfont=dict(size=8),
            marker=dict(size=10, color=ESC_PALETTE[i % len(ESC_PALETTE)],
                        line=dict(color='white', width=1)),
            hovertemplate='<b>%{text}</b><br>Rang sondage: %{x}<br>Rang officiel: %{y}<extra></extra>'
        ))
    max_rank = max(poll_df['rank'].max(), poll_df['poll_rank'].max()) + 1
    fig.add_shape(type='line', x0=1, y0=1, x1=max_rank, y1=max_rank,
                  line=dict(color='gray', dash='dot', width=1.5))
    fig.update_layout(
        title='🔮 Sondage public vs classement officiel<br><sup>Points sur la diagonale = accord parfait jury/public</sup>',
        xaxis_title='Rang dans le sondage (public)',
        yaxis_title='Rang officiel',
        xaxis=dict(autorange='reversed'),
        yaxis=dict(autorange='reversed'),
        plot_bgcolor='#f9f9fc', height=550
    )
    return fig


# ── Dashboard principal ───────────────────────────────────────────────────────

def build_dashboard(winners, wins, points, standings, jt,
                    pairs, bias, poll_comp,
                    output_path="outputs/dashboard.html",
                    countries=None):
    """
    Génère un fichier HTML unique avec tous les graphiques.
    Ouvre outputs/dashboard.html dans ton navigateur.
    """
    if countries is None:
        countries = ['Sweden', 'Italy', 'France', 'Ukraine', 'Portugal', 'Switzerland']

    # Génère tous les graphiques
    figs = {
        'winners':    fig_winners_table(winners),
        'wins':       fig_wins_by_country(wins),
        'points':     fig_total_points(points),
        'evolution':  fig_score_evolution(standings, countries),
        'jt':         fig_jury_vs_televote(jt),
        'heatmap':    fig_voting_heatmap(pairs),
        'bias':       fig_regional_bias(bias),
        'poll':       fig_poll_scatter(poll_comp),
    }

    # Convertit en HTML embarquable
    html_blocks = {k: _fig_to_html(v) for k, v in figs.items()}

    # ── Template HTML ──────────────────────────────────────────────────────────
    songs = standings.nlargest(8, 'total_score')[['year', 'song_name', 'contestant', 'total_score']]
    songs.columns = ['Année', 'Titre', 'Pays', 'Points']
    flows = pairs.head(8).copy()
    flows.columns = ['De', 'Vers', 'Points']
    rankings = [('Chansons les mieux classées en points', songs), ('Votes cumulés · jury et public', flows)]
    standings.to_csv('outputs/songs.csv', index=False)
    pairs.to_csv('outputs/votes.csv', index=False)

    tables = ''.join(
        f'<article><h2>{title}</h2>{frame.to_html(index=False, border=0, float_format="{:.2f}".format)}</article>'
        for title, frame in rankings
    )
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Eurovision Data Analysis</title>
<script>{get_plotlyjs()}</script>
<style>
    :root {{
    --blue:   {ESC_BLUE};
    --yellow: {ESC_YELLOW};
    --red:    {ESC_RED};
    --bg:     #f4f6fb;
    --card:   #ffffff;
    --text:   #1a1a2e;
    --muted:  #6b7280;
  }}

  * {{ box-sizing: border-box; margin: 0; padding: 0; }}

  body {{
    font-family: 'Inter', sans-serif;
    background: var(--bg);
    color: var(--text);
    min-height: 100vh;
  }}

  /* ── Header ── */
  header {{
    background: linear-gradient(135deg, var(--blue) 0%, #001a6e 60%, #0d0d2b 100%);
    padding: 48px 40px 36px;
    text-align: center;
    position: relative;
    overflow: hidden;
  }}
  header::before {{
    content: '';
    position: absolute; inset: 0;
    background: radial-gradient(ellipse at 30% 50%, rgba(255,204,0,.15) 0%, transparent 60%),
                radial-gradient(ellipse at 70% 50%, rgba(230,57,70,.10) 0%, transparent 60%);
  }}
  header h1 {{
    font-family: 'Montserrat', sans-serif;
    font-weight: 900;
    font-size: clamp(2rem, 5vw, 3.5rem);
    color: white;
    letter-spacing: -1px;
    position: relative;
  }}
  header h1 span {{ color: var(--yellow); }}
  header p {{
    color: rgba(255,255,255,.65);
    margin-top: 10px;
    font-size: 1rem;
    position: relative;
  }}
  .stars {{
    font-size: 1.4rem;
    letter-spacing: 6px;
    margin-bottom: 12px;
    position: relative;
  }}

  /* ── Navbar ── */
  nav {{
    background: white;
    border-bottom: 3px solid var(--yellow);
    position: sticky; top: 0; z-index: 100;
    box-shadow: 0 2px 12px rgba(0,0,0,.08);
  }}
  nav ul {{
    display: flex; flex-wrap: wrap;
    list-style: none;
    max-width: 1200px; margin: 0 auto;
    padding: 0 20px;
  }}
  nav ul li a {{
    display: block;
    padding: 14px 18px;
    text-decoration: none;
    font-family: 'Montserrat', sans-serif;
    font-weight: 600;
    font-size: .82rem;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: .5px;
    transition: color .2s, border-bottom .2s;
    border-bottom: 3px solid transparent;
    margin-bottom: -3px;
  }}
  nav ul li a:hover {{ color: var(--blue); border-bottom-color: var(--blue); }}

  /* ── Layout ── */
  main {{
    max-width: 1200px;
    margin: 0 auto;
    padding: 40px 20px 80px;
    display: flex; flex-direction: column; gap: 32px;
  }}

  /* ── Cards ── */
  .card {{
    background: var(--card);
    border-radius: 16px;
    padding: 28px 24px 20px;
    box-shadow: 0 2px 16px rgba(0,0,51,.06);
    border: 1px solid rgba(0,0,0,.05);
    transition: box-shadow .2s;
  }}
  .card:hover {{ box-shadow: 0 6px 32px rgba(0,0,51,.11); }}

  .card-header {{
    display: flex; align-items: center; gap: 12px;
    margin-bottom: 18px;
    padding-bottom: 14px;
    border-bottom: 2px solid var(--bg);
  }}
  .card-header .icon {{
    width: 40px; height: 40px;
    background: linear-gradient(135deg, var(--blue), #4f7fe8);
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.2rem;
  }}
  .card-header h2 {{
    font-family: 'Montserrat', sans-serif;
    font-weight: 700; font-size: 1.1rem;
    color: var(--text);
  }}
  .card-header p {{
    font-size: .82rem; color: var(--muted); margin-top: 2px;
  }}

  /* grilles */
  .grid-2 {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(480px, 1fr));
    gap: 32px;
  }}

  /* ── Stats KPI bar ── */
  .kpi-bar {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 16px;
    margin-bottom: 8px;
  }}
  .kpi {{
    background: linear-gradient(135deg, var(--blue) 0%, #1a3a8f 100%);
    border-radius: 12px;
    padding: 20px 16px;
    color: white;
    text-align: center;
  }}
  .kpi .value {{
    font-family: 'Montserrat', sans-serif;
    font-weight: 900; font-size: 2rem;
    color: var(--yellow);
  }}
  .kpi .label {{
    font-size: .78rem; opacity: .8;
    text-transform: uppercase; letter-spacing: .5px;
    margin-top: 4px;
  }}

  /* ── Footer ── */
  footer {{
    text-align: center;
    padding: 24px;
    font-size: .8rem;
    color: var(--muted);
    border-top: 1px solid #e5e7eb;
  }}
  .ranking {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,410px),1fr)); gap:20px; margin:24px 0; }}
  .ranking article {{ background:white; padding:22px; border-radius:16px; overflow:auto; color:#152245; }}
  .ranking h2 {{ font-size:1.02rem; margin-bottom:16px; }}
  .ranking table {{ width:100%; border-collapse:collapse; font-size:14px; font-variant-numeric:tabular-nums; }}
  .ranking th, .ranking td {{ padding:9px 6px; text-align:left; border-bottom:1px solid #edf0f6; }}
  .ranking th {{ background:#eef3ff; color:#23489a; }}
  .ranking tr > :last-child {{ text-align:right; font-weight:bold; }}
</style>
</head>
<body>

<header>
  <div class="stars">★ ★ ★ ★ ★ ★ ★ ★ ★ ★ ★ ★</div>
  <h1>Eurovision <span>Data</span> Analysis</h1>
  <p>Analyse des éditions 2016–2023 · Jury · Télévote · Sondages</p>
</header>

<nav>
  <ul>
    <li><a href="#kpis">📊 Stats globales</a></li>
    <li><a href="#winners">🏆 Vainqueurs</a></li>
    <li><a href="#points">📈 Points</a></li>
    <li><a href="#evolution">📉 Évolution</a></li>
    <li><a href="#jurytv">⚖️ Jury vs TV</a></li>
    <li><a href="#votes">🗳️ Votes</a></li>
    <li><a href="#region">🌍 Régions</a></li>
    <li><a href="#poll">🔮 Sondages</a></li>
  </ul>
</nav>

<main>

  <!-- KPIs -->
  <section id="kpis">
    <div class="kpi-bar">
      <div class="kpi">
        <div class="value">{standings['contestant'].nunique()}</div>
        <div class="label">Pays finalistes uniques</div>
      </div>
      <div class="kpi">
        <div class="value">{winners['total_score'].max()}</div>
        <div class="label">Score max (2016–2023)</div>
      </div>
      <div class="kpi">
        <div class="value">{int(standings['total_score'].mean())}</div>
        <div class="label">Score moyen en finale</div>
      </div>
      <div class="kpi">
        <div class="value">7</div>
        <div class="label">Éditions analysées</div>
      </div>
    </div>
  </section>
  <div class="ranking">{tables}</div>

  <!-- Vainqueurs -->
  <section id="winners" class="card">
    <div class="card-header">
      <div class="icon">🏆</div>
      <div>
        <h2>Palmarès</h2>
        <p>Vainqueurs et scores de chaque édition</p>
      </div>
    </div>
    {html_blocks['winners']}
  </section>

  <!-- Victoires + Points totaux -->
  <div class="grid-2">
    <section id="wins" class="card">
      <div class="card-header">
        <div class="icon">🥇</div>
        <div><h2>Victoires par pays</h2></div>
      </div>
      {html_blocks['wins']}
    </section>

    <section id="points" class="card">
      <div class="card-header">
        <div class="icon">📊</div>
        <div>
          <h2>Points totaux reçus</h2>
          <p>Cumul sur toutes les éditions</p>
        </div>
      </div>
      {html_blocks['points']}
    </section>
  </div>

  <!-- Évolution -->
  <section id="evolution" class="card">
    <div class="card-header">
      <div class="icon">📈</div>
      <div>
        <h2>Évolution des scores</h2>
        <p>Score total par pays et par année</p>
      </div>
    </div>
    {html_blocks['evolution']}
  </section>

  <!-- Jury vs Télévote + Heatmap -->
  <div class="grid-2">
    <section id="jurytv" class="card">
      <div class="card-header">
        <div class="icon">⚖️</div>
        <div>
          <h2>Jury vs Télévote</h2>
          <p>Qui est favorisé par les pros vs le public ?</p>
        </div>
      </div>
      {html_blocks['jt']}
    </section>

    <section id="region" class="card">
      <div class="card-header">
        <div class="icon">🌍</div>
        <div>
          <h2>Biais régional</h2>
          <p>Vote-t-on plus pour sa région géographique ?</p>
        </div>
      </div>
      {html_blocks['bias']}
    </section>
  </div>

  <!-- Heatmap votes -->
  <section id="votes" class="card">
    <div class="card-header">
      <div class="icon">🗳️</div>
      <div>
        <h2>Matrice des votes</h2>
        <p>Points distribués entre pays (jury + télévote cumulés)</p>
      </div>
    </div>
    {html_blocks['heatmap']}
  </section>

  <!-- Sondage -->
  <section id="poll" class="card">
    <div class="card-header">
      <div class="icon">🔮</div>
      <div>
        <h2>Sondage public vs officiel</h2>
        <p>Accord entre le vote des fans et le classement final</p>
      </div>
    </div>
    {html_blocks['poll']}
  </section>

</main>

<footer>
  Données : Kaggle — diamondsnake/eurovision-song-contest-data &nbsp;·&nbsp;
  Visualisation : Python · Plotly &nbsp;·&nbsp;
  2016–2023
</footer>

</body>
</html>"""

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"✅ Dashboard généré : {os.path.abspath(output_path)}")
    print("   Ouvre ce fichier dans ton navigateur !")
    return output_path