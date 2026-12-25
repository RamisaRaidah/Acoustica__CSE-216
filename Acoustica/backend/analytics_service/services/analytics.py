from flask import json
from storage_service.services import storage
from db import execute_sql
import logging
import sys

from flask_jwt_extended import get_jwt_identity
from utils.ai_agent import generate_response

import random
import difflib

logging.basicConfig(
    level = logging.INFO,
    format = "%(asctime)s [%(levelname)s] %(message)s",
    stream=sys.stdout
)

### search_song ###
def search_song(seed):
    seed = seed.lower().replace(" ", "")
    param = (f"%{seed}%",)

    songs_query = """
        SELECT s.song_id, s.album_id, s.title, a.title album_title, ar.artist_id owner_id, ar.stage_name owner_name, s.length, s.asset_id
        FROM song s JOIN album a ON (s.album_id = a.album_id) JOIN artist ar ON (a.owner_id = ar.artist_id)
        WHERE LOWER(REPLACE(s.title, ' ', '')) LIKE %s
        LIMIT 5
    """

    songs = execute_sql(songs_query, param, fetch_all = True) or []

    return {"songs": songs}, 200

### search_album ###
def search_album(seed):
    seed = seed.lower().replace(" ", "")
    param = (f"%{seed}%",)

    albums_query = """
        SELECT a.album_id, a.title, ar.stage_name owner_name, a.asset_id
        FROM album a JOIN artist ar ON (a.owner_id = ar.artist_id)
        WHERE LOWER(REPLACE(title, ' ', '')) LIKE %s
        LIMIT 5
    """

    albums = execute_sql(albums_query, param, fetch_all = True) or []

    return {"albums": albums}, 200

### search_artist ###
def search_artist(seed):
    seed = seed.lower().replace(" ", "")
    param = (f"%{seed}%",)

    artists_query = """
        SELECT a.artist_id, a.stage_name artist_name, u.asset_id
        FROM artist a JOIN users u ON (a.artist_id = u.user_id)
        WHERE LOWER(REPLACE(stage_name, ' ', '')) LIKE %s
        LIMIT 5
    """

    artists = execute_sql(artists_query, param, fetch_all = True) or []

    return {"artists": artists}, 200

### search_playlist ###
def search_playlist(seed):
    seed = seed.lower().replace(" ", "")
    param = (f"%{seed}%",)

    playlists_query = """
        SELECT p.playlist_id, p.title, p.creator_id, (u.first_name || ' ' || u.last_name) creator_name, p.asset_id
        FROM playlist p JOIN users u ON (p.creator_id = u.user_id)
        WHERE LOWER(REPLACE(title, ' ', '')) LIKE %s
        LIMIT 5
    """

    playlists = execute_sql(playlists_query, param, fetch_all = True) or []

    return {"playlists": playlists}, 200

def recommend_song():
    return ("recommend_song")

def generate_mix():
    return ("generate_mix")

def generate_playlist():
    return ("generate_playlist")

def recommend_collaborators(artist_id):
    return (f"recommend_collaborators {artist_id}")

def view_audience_overlap(artist_id):
    return (f"view_audience_overlap {artist_id}")

def get_listener_analytics(listener_id):
    return (f"get_listener_analytics {listener_id}")

def get_artist_analytics(artist_id):
    return (f"get_artist_analytics {artist_id}")

def get_artist_sales_stats(artist_id):
    return (f"get_artist_sales_stats {artist_id}")

def get_family_analytics(family_id):
    return (f"get_family_analytics {family_id}")

### get_countries ###
def get_countries():
    result = execute_sql(
        "SELECT country_id, country_name FROM country ORDER BY country_name",
        fetch_all=True
    )

    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200

### get_languages ###
def get_languages():
    result = execute_sql(
        "SELECT language_id, language_name FROM language ORDER BY language_name",
        fetch_all=True
    )
    
    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200

### get_genres ###
def get_genres():
    result = execute_sql(
        "SELECT genre_id, genre_name FROM genre ORDER BY genre_name",
        fetch_all=True
    )
    
    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200

### get_moods ###
def get_moods():
    result = execute_sql(
        "SELECT mood_id, mood_name FROM mood ORDER BY mood_name",
        fetch_all=True
    )
    
    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200

### get_instruments ###
def get_instruments():
    result = execute_sql(
        "SELECT instrument_id, instrument_name FROM instrument ORDER BY instrument_name",
        fetch_all=True
    )
    
    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200
    
### get_trending_songs ###
def get_trending_songs():
    result = execute_sql("SELECT * FROM fn_get_trending_songs(10, NULL, NULL, NULL, NULL, NULL)", fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200

### get_popular_songs ###
def get_popular_songs():
    result = execute_sql("SELECT * FROM fn_get_popular_songs(10, NULL, NULL, NULL, NULL, NULL)", fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200
    
### get_recommended_songs ###
def get_recommended_songs():
    result = execute_sql("SELECT * FROM fn_get_recommended_songs(%s, 50, NULL, NULL, NULL, NULL, NULL)", (get_jwt_identity(),), fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200

### get_trending_artists ###
def get_trending_artists():
    result = execute_sql("SELECT * FROM fn_get_trending_artists(9, NULL, NULL, NULL)", fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data"}, 500
    elif result is None:
        return [], 200
    else:
        for r in result:
            if r['profile_picture']:
                signed_url = storage.generate_signed_url(r['profile_picture'])
                if signed_url:
                    r['profile_picture'] = signed_url
                else:
                    r['profile_picture'] = "null"
            else:
                r['profile_picture'] = "null"

        return result, 200 

### get_popular_artists ###
def get_popular_artists():
    result = execute_sql("SELECT * FROM fn_get_popular_artists(9, NULL, NULL, NULL)", fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data"}, 500
    elif result is None:
        return [], 200
    else:
        for r in result:
            if r['profile_picture']:
                signed_url = storage.generate_signed_url(r['profile_picture'])
                if signed_url:
                    r['profile_picture'] = signed_url
                else:
                    r['profile_picture'] = "null"
            else:
                r['profile_picture'] = "null"

        return result, 200 
    
### get_genre_trending_songs_ ###
def get_genre_trending_songs(genre_id):
    result = execute_sql("SELECT * FROM fn_get_trending_songs(5, %s , NULL, NULL, NULL, NULL)", (genre_id,), fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200

### get_genre_popular_songs ###
def get_genre_popular_songs(genre_id):
    result = execute_sql("SELECT * FROM fn_get_popular_songs(10, %s , NULL, NULL, NULL, NULL)", (genre_id,), fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200

### get_genre_recommended_songs ###
def get_genre_recommended_songs(genre_id):
    result = execute_sql("SELECT * FROM fn_get_recommended_songs(%s, 10, %s, NULL , NULL , NULL, NULL)", (get_jwt_identity(), genre_id), fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200
    
### get_mood_trending_songs_ ###
def get_mood_trending_songs(mood_id):
    result = execute_sql("SELECT * FROM fn_get_trending_songs(5, NULL, %s , NULL, NULL, NULL)", (mood_id,), fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200

### get_mood_popular_songs ###
def get_mood_popular_songs(mood_id):
    result = execute_sql("SELECT * FROM fn_get_popular_songs(10, NULL, %s , NULL, NULL, NULL)", (mood_id,), fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200

### get_mood_recommended_songs ###
def get_mood_recommended_songs(mood_id):
    result = execute_sql("SELECT * FROM fn_get_recommended_songs(%s, 10, NULL, %s , NULL , NULL, NULL)", (get_jwt_identity(), mood_id), fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200
    
### get_language_trending_songs_ ###
def get_language_trending_songs(language_id):
    result = execute_sql("SELECT * FROM fn_get_trending_songs(5, NULL, NULL , %s , NULL, NULL)", (language_id,), fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200

### get_language_popular_songs ###
def get_language_popular_songs(language_id):
    result = execute_sql("SELECT * FROM fn_get_popular_songs(10, NULL, NULL , %s , NULL, NULL)", (language_id,), fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200

### get_language_recommended_songs ###
def get_language_recommended_songs(language_id):
    result = execute_sql("SELECT * FROM fn_get_recommended_songs(%s, 10, NULL, NULL , %s , NULL, NULL)", (get_jwt_identity(), language_id), fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200
    
### get_instrument_trending_songs_ ###
def get_instrument_trending_songs(instrument_id):
    result = execute_sql("SELECT * FROM fn_get_trending_songs(5, NULL, NULL , NULL , %s, NULL)", (instrument_id,), fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200

### get_instrument_popular_songs ###
def get_instrument_popular_songs(instrument_id):
    result = execute_sql("SELECT * FROM fn_get_popular_songs(10, NULL, NULL , NULL , %s, NULL)", (instrument_id,), fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200

### get_instrument_recommended_songs ###
def get_instrument_recommended_songs(instrument_id):
    result = execute_sql("SELECT * FROM fn_get_recommended_songs(%s, 10, NULL, NULL , NULL , %s, NULL)", (get_jwt_identity(), instrument_id), fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return result, 200
    
### add_cover_picture_urls ###
def add_cover_picture_urls(songs):
    rows = execute_sql("""
        SELECT s.song_id, al.cover_picture
        FROM song s JOIN album al ON al.album_id = s.album_id
        WHERE s.song_id = ANY(%s)
    """, ([song["song_id"] for song in songs],), fetch_all = True)

    # If this lookup fails, the songs are still returned, just without covers
    covers = {row["song_id"]: row["cover_picture"] for row in (rows or [])}

    for song in songs:
        cover_picture = covers.get(song["song_id"])
        song["cover_picture_url"] = storage.generate_signed_url(cover_picture) if cover_picture else None

    return songs

### get_artist_trending_songs_ ###
def get_artist_trending_songs(artist_id):
    result = execute_sql("SELECT * FROM fn_get_trending_songs(5, NULL, NULL , NULL , NULL,  %s)", (artist_id,), fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return add_cover_picture_urls(result), 200

### get_artist_popular_songs ###
def get_artist_popular_songs(artist_id):
    result = execute_sql("SELECT * FROM fn_get_popular_songs(10, NULL, NULL , NULL , NULL, %s)", (artist_id,), fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data!"}, 500
    elif result is None:
        return [], 200
    else:
        return add_cover_picture_urls(result), 200
    

##################### Artist Public Profile page Stats #####################
def get_artist_stats(artist_id):
    top_songs_result = execute_sql("""
        SELECT 
            DISTINCT
            s.song_id,
            s.title,
            s.play_count,
            alb.cover_picture
        FROM song s
        JOIN song_artist sa ON sa.song_id = s.song_id
        JOIN album alb ON alb.album_id = s.album_id
        WHERE sa.artist_id = %s
        ORDER BY s.play_count DESC
        LIMIT 4
    """, (artist_id,), fetch_all=True)

    top_songs = []
    for song in (top_songs_result or []):
        song_data = dict(song)
        cover_picture = song_data.pop("cover_picture")
        song_data["cover_picture_url"] = storage.generate_signed_url(cover_picture) if cover_picture else None
        top_songs.append(song_data)

    monthly_listeners_sql = """
        SELECT 
            TO_CHAR(DATE_TRUNC('month', ssh.date_time), 'Mon') AS month,
            COUNT(DISTINCT ssh.listener_id) AS listener_count
        FROM song_stream_history ssh
        JOIN song_artist sa ON sa.song_id = ssh.song_id
        WHERE sa.artist_id = %s
        AND ssh.date_time >= NOW() - INTERVAL '6 months'
        GROUP BY DATE_TRUNC('month', ssh.date_time)
        ORDER BY DATE_TRUNC('month', ssh.date_time)
    """
    monthly_result = execute_sql(monthly_listeners_sql, (artist_id,), fetch_all=True)
    monthly_listeners = [dict(row) for row in (monthly_result or [])]

    total_plays_sql = """
        SELECT SUM(s.play_count) AS total_plays
        FROM song s
        JOIN song_artist sa ON sa.song_id = s.song_id
        WHERE sa.artist_id = %s
    """
    total_result = execute_sql(total_plays_sql, (artist_id,), fetch_one=True)
    total_plays = total_result["total_plays"] if total_result and total_result["total_plays"] else 0

    return {
        "top_songs": top_songs,
        "monthly_listeners": monthly_listeners,
        "total_plays": int(total_plays)
    }, 200

### get_smart_recommendations ###
def get_smart_recommendations(prompt):
    if not isinstance(prompt, str) or not prompt.strip():
        return {"error": "Tell us what you'd like to listen to."}, 400

    # filter name -> (table, id column, name column)
    sources = {
        "genres": ("genre", "genre_id", "genre_name"),
        "moods": ("mood", "mood_id", "mood_name"),
        "languages": ("language", "language_id", "language_name"),
        "instruments": ("instrument", "instrument_id", "instrument_name"),
        "artists": ("artist", "artist_id", "stage_name"),
    }

    catalog = {}
    for field, (table, id_col, name_col) in sources.items():
        rows = execute_sql(f"SELECT {id_col}, {name_col} FROM {table}", fetch_all=True)
        if rows is False:
            return {"error": "couldn't fetch data"}, 500
        catalog[field] = rows or []

    try:
        response = generate_response(
            prompt,
            {field: [row[sources[field][2]] for row in rows] for field, rows in catalog.items()}
        )
        filters = json.loads(response)
        if not isinstance(filters, dict):
            raise ValueError("Gemini did not return a JSON object")
    except Exception as e:
        logging.exception(f"Smart recommendation agent failed: {e}")
        return {"error": "The recommendation assistant is unavailable. Please try again shortly."}, 503

    logging.info(f"Smart recommendation filters: {filters}")

    requested, matched = {}, {}
    for field, (_, id_col, name_col) in sources.items():
        requested[field] = filters.get(field) or []
        found = (fuzzy_match(name, catalog[field], name_col) for name in requested[field])
        matched[field] = list({row[id_col] for row in found if row})

    where_clauses, where_params = [], []

    # Language and artist are hard filters. If the user asked for one we don't
    # have, return nothing instead of unrelated songs.
    if requested["languages"]:
        if not matched["languages"]:
            return [], 200
        where_clauses.append("s.language_id = ANY(%s)")
        where_params.append(matched["languages"])

    if requested["artists"]:
        if not matched["artists"]:
            return [], 200
        where_clauses.append(
            "EXISTS (SELECT 1 FROM song_artist sa WHERE sa.song_id = s.song_id AND sa.artist_id = ANY(%s))"
        )
        where_params.append(matched["artists"])

    # Genre, mood and instrument are soft filters: one point per matching tag.
    score_parts, score_params = [], []
    for field, table, id_col in (
        ("genres", "song_genre", "genre_id"),
        ("moods", "song_mood", "mood_id"),
        ("instruments", "song_instrument", "instrument_id"),
    ):
        if matched[field]:
            score_parts.append(
                f"(SELECT COUNT(*) FROM {table} t WHERE t.song_id = s.song_id AND t.{id_col} = ANY(%s))"
            )
            score_params.append(matched[field])

    # Nothing usable to search by.
    if not where_clauses and not score_parts:
        return [], 200

    score_sql = " + ".join(score_parts) if score_parts else "0"
    where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""
    min_score_sql = "WHERE r.score > 0" if score_parts else ""

    command = f"""
        SELECT r.song_id, r.title, r.album_id, r.album_title, r.language_id, r.language,
               r.length, r.release_date, r.play_count, r.owner_id, r.owner_name, r.asset_id
        FROM (
            SELECT
                s.song_id,
                s.title,
                s.album_id,
                a.title AS album_title,
                s.language_id,
                l.language_name AS language,
                s.length,
                s.release_date,
                s.play_count,
                a.owner_id,
                ar.stage_name AS owner_name,
                s.asset_id,
                {score_sql} AS score
            FROM song s
            JOIN album a ON (s.album_id = a.album_id)
            JOIN artist ar ON (a.owner_id = ar.artist_id)
            JOIN language l ON (s.language_id = l.language_id)
            {where_sql}
        ) r
        {min_score_sql}
        ORDER BY r.score DESC, r.play_count DESC
        LIMIT 15
    """

    result = execute_sql(command, score_params + where_params, fetch_all = True)

    if result is False:
        return {"error": "couldn't fetch data"}, 500
    return result or [], 200

### Helper functions ###
def fuzzy_match(name, items, key):
    if not isinstance(name, str):
        return None
    lookup = {i[key].lower(): i for i in items}
    matches = difflib.get_close_matches(name.strip().lower(), list(lookup), n = 1, cutoff = 0.8)
    return lookup[matches[0]] if matches else None