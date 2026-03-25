"""
Cricket Analytics API
=====================
100% legal - powered by Cricsheet.org open data (CC BY 4.0 license)
Built with FastAPI + Python

Run locally:
    pip install fastapi uvicorn pandas requests
    python setup_data.py        # downloads data once
    uvicorn main:app --reload

Deploy free:
    Railway.app / Render.com / Fly.io
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import json
import os
from pathlib import Path
from typing import Optional

app = FastAPI(
    title="Cricket Analytics API",
    description="""
## Cricket Analytics API 🏏

A powerful cricket analytics API built on **Cricsheet open data** (100% legal, CC BY 4.0).

### Features
- Player batting & bowling stats
- Team performance analytics
- Head-to-head comparisons
- Win probability by match format
- Top performers (batting/bowling)
- Match results history

### Data Source
All data from [Cricsheet.org](https://cricsheet.org) - free and openly licensed.
    """,
    version="1.0.0",
    contact={
        "name": "Cricket Analytics API",
        "url": "https://rapidapi.com",
    },
    license_info={
        "name": "Data: CC BY 4.0 (Cricsheet)",
        "url": "https://cricsheet.org/license/",
    },
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Data Loading ──────────────────────────────────────────────────────────────

DATA_DIR = Path("data")

def load_data(format: str = "t20"):
    """Load ball-by-ball CSV data for a given format."""
    path = DATA_DIR / f"{format}_bbb.csv"
    if not path.exists():
        raise HTTPException(
            status_code=503,
            detail=f"Data not loaded. Run setup_data.py first. Missing: {path}"
        )
    return pd.read_csv(path, low_memory=False)

def load_match_data(format: str = "t20"):
    path = DATA_DIR / f"{format}_matches.csv"
    if not path.exists():
        raise HTTPException(status_code=503, detail=f"Match data missing: {path}")
    return pd.read_csv(path, low_memory=False)

# ── Root ──────────────────────────────────────────────────────────────────────

@app.get("/", tags=["Info"])
def root():
    return {
        "api": "Cricket Analytics API",
        "version": "1.0.0",
        "status": "running",
        "data_source": "cricsheet.org (CC BY 4.0)",
        "docs": "/docs",
        "endpoints": [
            "/player/batting",
            "/player/bowling",
            "/team/stats",
            "/team/head-to-head",
            "/matches/results",
            "/leaderboard/batting",
            "/leaderboard/bowling",
            "/analytics/win-factors",
        ]
    }

# ── Player Endpoints ──────────────────────────────────────────────────────────

@app.get("/player/batting", tags=["Player"])
def player_batting_stats(
    player: str = Query(..., description="Player name, e.g. 'V Kohli'"),
    format: str = Query("t20", description="Match format: t20, odi, test, ipl")
):
    """
    Get batting statistics for a player.
    Returns: innings, runs, average, strike rate, 50s, 100s, highest score.
    """
    df = load_data(format)
    pdf = df[df["striker"].str.lower() == player.lower()]

    if pdf.empty:
        raise HTTPException(status_code=404, detail=f"Player '{player}' not found in {format} data.")

    innings_df = pdf.groupby("match_id")
    innings = len(innings_df)
    total_runs = int(pdf["runs_off_bat"].sum())
    balls_faced = int(pdf["ball"].count())
    dismissals = int(pdf["wicket_type"].notna().sum())
    average = round(total_runs / dismissals, 2) if dismissals > 0 else float("inf")
    strike_rate = round((total_runs / balls_faced) * 100, 2) if balls_faced > 0 else 0

    # innings scores
    innings_scores = pdf.groupby("match_id")["runs_off_bat"].sum()
    fifties = int((innings_scores >= 50).sum())
    hundreds = int((innings_scores >= 100).sum())
    highest = int(innings_scores.max())

    return {
        "player": player,
        "format": format,
        "innings": innings,
        "runs": total_runs,
        "balls_faced": balls_faced,
        "dismissals": dismissals,
        "not_outs": innings - dismissals,
        "average": average,
        "strike_rate": strike_rate,
        "fifties": fifties,
        "hundreds": hundreds,
        "highest_score": highest,
    }


@app.get("/player/bowling", tags=["Player"])
def player_bowling_stats(
    player: str = Query(..., description="Player name, e.g. 'JJ Bumrah'"),
    format: str = Query("t20", description="Match format: t20, odi, test, ipl")
):
    """
    Get bowling statistics for a player.
    Returns: wickets, economy, average, strike rate, best bowling figures.
    """
    df = load_data(format)
    pdf = df[df["bowler"].str.lower() == player.lower()]

    if pdf.empty:
        raise HTTPException(status_code=404, detail=f"Player '{player}' not found as bowler in {format} data.")

    balls = int(pdf["ball"].count())
    overs = round(balls / 6, 1)
    runs_conceded = int(pdf["runs_off_bat"].sum() + pdf["extras"].sum())
    wickets = int(pdf["wicket_type"].notna().sum())
    economy = round((runs_conceded / balls) * 6, 2) if balls > 0 else 0
    bowling_avg = round(runs_conceded / wickets, 2) if wickets > 0 else float("inf")
    bowling_sr = round(balls / wickets, 2) if wickets > 0 else float("inf")

    # best innings figures
    innings_wkts = pdf.groupby("match_id").apply(
        lambda x: pd.Series({
            "wickets": x["wicket_type"].notna().sum(),
            "runs": x["runs_off_bat"].sum() + x["extras"].sum()
        })
    )
    best_row = innings_wkts.sort_values(["wickets", "runs"], ascending=[False, True]).iloc[0]
    best_figures = f"{int(best_row['wickets'])}/{int(best_row['runs'])}"

    return {
        "player": player,
        "format": format,
        "matches": int(pdf["match_id"].nunique()),
        "balls": balls,
        "overs": overs,
        "runs_conceded": runs_conceded,
        "wickets": wickets,
        "economy": economy,
        "average": bowling_avg,
        "strike_rate": bowling_sr,
        "best_figures": best_figures,
    }


# ── Team Endpoints ────────────────────────────────────────────────────────────

@app.get("/team/stats", tags=["Team"])
def team_stats(
    team: str = Query(..., description="Team name, e.g. 'India'"),
    format: str = Query("t20", description="Match format: t20, odi, test, ipl")
):
    """
    Get overall team performance statistics.
    Returns: matches, wins, losses, win rate, avg score, avg wickets lost.
    """
    mdf = load_match_data(format)

    team_matches = mdf[
        (mdf["team1"].str.lower() == team.lower()) |
        (mdf["team2"].str.lower() == team.lower())
    ]

    if team_matches.empty:
        raise HTTPException(status_code=404, detail=f"Team '{team}' not found in {format} data.")

    matches = len(team_matches)
    wins = int((team_matches["winner"].str.lower() == team.lower()).sum())
    losses = matches - wins
    win_rate = round((wins / matches) * 100, 1) if matches > 0 else 0

    return {
        "team": team,
        "format": format,
        "matches": matches,
        "wins": wins,
        "losses": losses,
        "win_rate_pct": win_rate,
    }


@app.get("/team/head-to-head", tags=["Team"])
def head_to_head(
    team1: str = Query(..., description="First team, e.g. 'India'"),
    team2: str = Query(..., description="Second team, e.g. 'Australia'"),
    format: str = Query("t20", description="Match format: t20, odi, test, ipl")
):
    """
    Head-to-head record between two teams.
    """
    mdf = load_match_data(format)

    h2h = mdf[
        (
            (mdf["team1"].str.lower() == team1.lower()) &
            (mdf["team2"].str.lower() == team2.lower())
        ) | (
            (mdf["team1"].str.lower() == team2.lower()) &
            (mdf["team2"].str.lower() == team1.lower())
        )
    ]

    if h2h.empty:
        raise HTTPException(status_code=404, detail=f"No matches found between {team1} and {team2} in {format}.")

    matches = len(h2h)
    team1_wins = int((h2h["winner"].str.lower() == team1.lower()).sum())
    team2_wins = int((h2h["winner"].str.lower() == team2.lower()).sum())
    no_result = matches - team1_wins - team2_wins

    return {
        "team1": team1,
        "team2": team2,
        "format": format,
        "total_matches": matches,
        f"{team1}_wins": team1_wins,
        f"{team2}_wins": team2_wins,
        "no_result": no_result,
        "last_5_results": h2h.tail(5)[["start_date", "winner", "venue"]].to_dict("records")
        if "start_date" in h2h.columns else []
    }


# ── Matches ───────────────────────────────────────────────────────────────────

@app.get("/matches/results", tags=["Matches"])
def match_results(
    team: Optional[str] = Query(None, description="Filter by team name"),
    format: str = Query("t20", description="Match format: t20, odi, test, ipl"),
    limit: int = Query(10, description="Number of results to return", le=50)
):
    """
    Get recent match results, optionally filtered by team.
    """
    mdf = load_match_data(format)

    if team:
        mdf = mdf[
            (mdf["team1"].str.lower() == team.lower()) |
            (mdf["team2"].str.lower() == team.lower())
        ]

    if mdf.empty:
        raise HTTPException(status_code=404, detail="No matches found.")

    cols = [c for c in ["start_date", "team1", "team2", "winner", "venue", "event"] if c in mdf.columns]
    results = mdf.tail(limit)[cols].to_dict("records")

    return {
        "format": format,
        "count": len(results),
        "matches": results
    }


# ── Leaderboards ──────────────────────────────────────────────────────────────

@app.get("/leaderboard/batting", tags=["Leaderboard"])
def batting_leaderboard(
    format: str = Query("t20", description="Match format: t20, odi, test, ipl"),
    min_innings: int = Query(10, description="Minimum innings to qualify"),
    limit: int = Query(10, description="Number of players to return", le=50)
):
    """
    Top batters by total runs with filters.
    """
    df = load_data(format)

    stats = df.groupby("striker").agg(
        innings=("match_id", "nunique"),
        runs=("runs_off_bat", "sum"),
        balls=("ball", "count"),
        dismissals=("wicket_type", lambda x: x.notna().sum())
    ).reset_index()

    stats = stats[stats["innings"] >= min_innings]
    stats["average"] = (stats["runs"] / stats["dismissals"].replace(0, float("inf"))).round(2)
    stats["strike_rate"] = ((stats["runs"] / stats["balls"]) * 100).round(2)
    stats = stats.sort_values("runs", ascending=False).head(limit)

    return {
        "format": format,
        "leaderboard": stats[["striker", "innings", "runs", "average", "strike_rate"]].rename(
            columns={"striker": "player"}
        ).to_dict("records")
    }


@app.get("/leaderboard/bowling", tags=["Leaderboard"])
def bowling_leaderboard(
    format: str = Query("t20", description="Match format: t20, odi, test, ipl"),
    min_wickets: int = Query(10, description="Minimum wickets to qualify"),
    limit: int = Query(10, description="Number of players to return", le=50)
):
    """
    Top bowlers by wickets taken with economy and average.
    """
    df = load_data(format)

    stats = df.groupby("bowler").agg(
        matches=("match_id", "nunique"),
        balls=("ball", "count"),
        runs=("runs_off_bat", "sum"),
        wickets=("wicket_type", lambda x: x.notna().sum())
    ).reset_index()

    stats = stats[stats["wickets"] >= min_wickets]
    stats["economy"] = ((stats["runs"] / stats["balls"]) * 6).round(2)
    stats["average"] = (stats["runs"] / stats["wickets"].replace(0, float("inf"))).round(2)
    stats = stats.sort_values("wickets", ascending=False).head(limit)

    return {
        "format": format,
        "leaderboard": stats[["bowler", "matches", "wickets", "economy", "average"]].rename(
            columns={"bowler": "player"}
        ).to_dict("records")
    }


# ── Analytics ─────────────────────────────────────────────────────────────────

@app.get("/analytics/win-factors", tags=["Analytics"])
def win_factors(
    format: str = Query("t20", description="Match format: t20, odi, test, ipl")
):
    """
    Analytical breakdown of win factors:
    - Toss winner advantage
    - Batting first vs second win rates
    """
    mdf = load_match_data(format)

    total = len(mdf)
    if total == 0:
        raise HTTPException(status_code=404, detail="No match data found.")

    result = {"format": format, "total_matches": total}

    # toss advantage
    if "toss_winner" in mdf.columns and "winner" in mdf.columns:
        toss_won_match = (mdf["toss_winner"] == mdf["winner"]).sum()
        result["toss_winner_wins_pct"] = round((toss_won_match / total) * 100, 1)

    # bat first vs second
    if "toss_decision" in mdf.columns and "winner" in mdf.columns and "toss_winner" in mdf.columns:
        bat_first = mdf[mdf["toss_decision"] == "bat"]
        if len(bat_first) > 0:
            bat_first_wins = (bat_first["toss_winner"] == bat_first["winner"]).sum()
            result["bat_first_win_pct"] = round((bat_first_wins / len(bat_first)) * 100, 1)

        field_first = mdf[mdf["toss_decision"] == "field"]
        if len(field_first) > 0:
            field_first_wins = (field_first["toss_winner"] == field_first["winner"]).sum()
            result["field_first_win_pct"] = round((field_first_wins / len(field_first)) * 100, 1)

    return result
