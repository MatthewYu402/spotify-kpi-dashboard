import psycopg2
from psycopg2.extras import execute_values
import glob
import json
import datetime
from datetime import datetime, timedelta, timezone
import requests
import base64
import os
import logging
import time

logging.basicConfig(
  level=logging.INFO,
  format='%(asctime)s - %(levelname)s - %(message)s',
  handlers=[
    logging.FileHandler("spotify_import.log"),
    logging.StreamHandler()
  ]
)

def create_conn():
  conn = psycopg2.connect(
    host="localhost",
    database="spotify_db",
    user="myu",
    password="myu-spotify"
  )
  
  cursor = conn.cursor()
  
  return conn, cursor

def create_tables(conn, cursor):
  # Create track tables first (no dependencies)  
  cursor.execute("""
    CREATE TABLE IF NOT EXISTS tracks (
      id SERIAL PRIMARY KEY,
      spotify_track_uri VARCHAR(255) NOT NULL,
      track_name VARCHAR(500) NOT NULL,
      duration_ms BIGINT NOT NULL,
      popularity INTEGER,
      explicit BOOLEAN DEFAULT FALSE,
      album_name VARCHAR(500),
      album_image_url VARCHAR(500),
      release_date DATE,
      artist_ids JSONB,
      last_updated TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
    )               
  """)
  
  # Create the streaming_history table (depends on tracks)
  # TIMESTAMP - Format: YYYY-MM-DD hh:mm:ss
  cursor.execute("""
    CREATE TABLE IF NOT EXISTS streaming_history (
      id SERIAL PRIMARY KEY,
      ts TIMESTAMPTZ NOT NULL,
      platform VARCHAR(200) NOT NULL,
      ms_played BIGINT NOT NULL,
      conn_country VARCHAR(2) NOT NULL,
      ip_addr INET,
      track_name VARCHAR(500) NOT NULL,
      artist_name VARCHAR(500) NOT NULL,
      album_name VARCHAR(500) NOT NULL,
      spotify_track_uri VARCHAR(255) NOT NULL,
      reason_start VARCHAR(255),
      reason_end VARCHAR(255),
      shuffle BOOLEAN DEFAULT FALSE,
      skipped BOOLEAN DEFAULT FALSE,
      offline BOOLEAN DEFAULT FALSE,
      offline_timestamp BIGINT,
      incognito_mode BOOLEAN DEFAULT FALSE
    )
  """)
  
  # logging information
  cursor.execute("""
    CREATE TABLE IF NOT EXISTS import_logs (
      id SERIAL PRIMARY KEY,
      filename VARCHAR(500) NOT NULL,
      records_imported INTEGER NOT NULL DEFAULT 0,
      import_timestamp TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP NOT NULL,
      status VARCHAR(50) NOT NULL DEFAULT 'pending',
      error_message TEXT -- Store error details if import fails
    )
  """)
  
  # user_tokens tables
  cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_tokens (
      id INTEGER PRIMARY KEY DEFAULT 1,
      access_token VARCHAR(500) NOT NULL,
      expiry TIMESTAMPTZ NOT NULL,
      created_at TIMESTAMPTZ NOT NULL
    )
    """
    )
  
  cursor.execute("CREATE INDEX IF NOT EXISTS idx_sh_ts ON streaming_history(ts)")
  cursor.execute("CREATE INDEX IF NOT EXISTS idx_sh_artist ON streaming_history(artist_name)")
  cursor.execute("CREATE INDEX IF NOT EXISTS idx_sh_ts_artist ON streaming_history(ts, artist_name)")
  cursor.execute("CREATE INDEX IF NOT EXISTS idx_sh_tracks_uri ON tracks(spotify_track_uri)")
  
  # Commit changes to database
  conn.commit()
  logging.info("Tables created successfully!")
  
  # TODO: FUTURE TABLES - users (OAuth); user_token (for OAuth tokens); real_time_plays (new plays from API)


def parse_release_date(date_str):
  if date_str is None:
    return None
  parts = date_str.split('-')
  if len(parts) == 3:
    return date_str
  elif len(parts) == 2:
    return f"{date_str}-01"
  else:
    return f"{date_str}-01-01"
  
def get_distinct_spotify_uris(cursor):
  """ Query the DB and return URIs"""
  cursor.execute("""
    SELECT DISTINCT spotify_track_uri
    FROM streaming_history
    WHERE spotify_track_uri NOT IN (
      SELECT spotify_track_uri FROM tracks
    )
  """)
  return [row[0] for row in cursor.fetchall()]  

def fetch_and_insert_tracks(conn, cursor, client_id, client_secret):
  """
  Fetch tracks using Spotify API
  """
  track_uris = get_distinct_spotify_uris(cursor)
  token = get_current_token(conn, cursor, client_id, client_secret)
  request_count = 0
  
  for uri in track_uris:
    # Refresh token every 500 requests as a safety net
    if request_count > 0 and request_count % 500 == 0:
      logging.info("Refreshing token...")
      token = get_current_token(conn, cursor, client_id, client_secret)
      
    track_id = uri.split(':')[-1]
    
    response = requests.get(
      f"https://api.spotify.com/v1/tracks/{track_id}",
      headers={"Authorization": f"Bearer {token}"}
    )

    # Handle expired token
    if response.status_code == 401:
      logging.warning("Token expired, refreshing...")
      token = get_current_token(conn, cursor, client_id, client_secret)
      # Retry with same request with new token
      response = requests.get(
        f"https://api.spotify.com/v1/tracks/{track_id}",
        headers={"Authorization": f"Bearer {token}"}
      )

    if response.status_code == 429:
      retry_after = int(response.headers.get('Retry-After', 5))
      if retry_after > 120:
        logging.error(f"Rate limit wait too long({retry_after}s) stopping")
        break
      logging.warning(f"Rate limited, waiting {retry_after} seconds...")
      time.sleep(retry_after)
      continue

    if response.status_code != 200:
      logging.error(f"Failed to fetch track {track_id}: {response.status_code}")
      continue
    
    request_count += 1
    data = response.json()
    
    # Get track info
    track_uri = data['uri']
    track_name = data['name']
    duration_ms = data['duration_ms']
    popularity = data.get('popularity', None)
    explicit = data['explicit']
    album_name = data['album']['name']
    images = data['album']['images']
    album_image_url = images[0]['url'] if images else None
    release_date = parse_release_date(data['album']['release_date'])
    artist_ids = json.dumps([artist['id'] for artist in data['artists']])
    last_updated = datetime.now()
    
    try:
      cursor.execute("""
        INSERT INTO tracks
        (spotify_track_uri, track_name, duration_ms, popularity, explicit, album_name, album_image_url, release_date, artist_ids, last_updated)
        VALUES (%s ,%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (spotify_track_uri) DO NOTHING
      """, (track_uri, track_name, duration_ms, popularity, explicit, album_name, album_image_url, release_date, artist_ids, last_updated))
      conn.commit()
      logging.info(f"Successfully inserted track: {track_name} ({track_id})")
    except Exception as e:
      conn.rollback()
      logging.error(f"Failed to insert track {track_id} - {track_name}: {str(e)}")
      
    time.sleep(10)  # Rate limiting
    
  
def get_current_token(conn, cursor, client_id, client_secret):
  """
  """
  cursor.execute("""
    SELECT EXISTS(SELECT 1 FROM user_tokens)
  """)
  
  row_exists = cursor.fetchone()[0]
  
  # Check for expiration
  if row_exists:
    cursor.execute("SELECT access_token, expiry FROM user_tokens WHERE id = 1")
    token, expiry = cursor.fetchone()
        
    current_time = datetime.now(timezone.utc) # fix the argument
    if (current_time < expiry):
      os.putenv('user_token', str(token))
      return token
    
    # Upsert & return
    new_token = fetch_spotify_token(client_id, client_secret)
    cursor.execute("""
      INSERT INTO user_tokens (id, access_token, expiry, created_at)
      VALUES (1, %s, %s, %s)
      ON CONFLICT (id) DO UPDATE SET
        access_token = EXCLUDED.access_token,
        expiry = EXCLUDED.expiry,
        created_at = EXCLUDED.created_at
    """,(new_token, current_time + timedelta(hours=1), current_time))
    
    conn.commit()
    os.putenv('user_token', str(new_token))
    return new_token
  
  # no row exists
  else:
    new_token = fetch_spotify_token(client_id, client_secret)
    current_time = datetime.now(timezone.utc)
    token_expiry = current_time + timedelta(hours=1)
    cursor.execute("""
      INSERT INTO user_tokens VALUES (1, %s, %s, %s)
    """, (new_token, token_expiry, current_time))
    
    conn.commit()
    os.putenv('user_token', str(new_token))
    return new_token

  
def fetch_spotify_token(client_id, client_secret):
  """
  Fetch with a POST request using the client id and secret
  """
  url = "https://accounts.spotify.com/api/token"
  
  # Spotify requires credentials as base64 encoded "client_id:client_secret"
  credentials = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
  
  headers = {
    "Authorization": f"Basic {credentials}",
    "Content-Type": "application/x-www-form-urlencoded"
  }
  
  body = {
    "grant_type": "client_credentials"
  }
  
  response = requests.post(url, headers=headers, data=body)
  
  if response.status_code != 200:
    raise Exception(f"Failed to fetch token: {response.status_code} {response.text}")
  
  return response.json()["access_token"]

def import_all_files(filepath, conn, cursor):
  # glob returns a list of file paths that match path name (i.e. pattern)
  for filename in glob.glob(filepath):
    # Query import logs
    cursor.execute("SELECT EXISTS(SELECT 1 FROM import_logs WHERE filename = %s AND status = 'success')", (filename,))
    
    # Returns a tuple
    in_logs = cursor.fetchone()[0]
    
    if in_logs:
      logging.info(f"Skipping {filename} - already processed")
      continue
    
    total_records = 0
    try:
      total_records = process_file(filename, cursor)
      cursor.execute(
        """
        INSERT INTO import_logs (filename, records_imported, status, error_message) VALUES (%s, %s, %s, %s)
        """, (filename, total_records, "success", None)
      )
      conn.commit()
      logging.info(f"Successfully importing {filename} - {total_records} records committed")
    except Exception as e:
      conn.rollback()
      cursor.execute(
          """
        INSERT INTO import_logs (filename, records_imported, status, error_message) VALUES (%s, %s, %s, %s)
        """, (filename, total_records, "failed", str(e))
      )
      conn.commit()
      logging.error(f"Failed to import {filename}: {str(e)}")


# Helper t oget rid of anonymized ip-addresses
def sanitize_ip(ip):
  if ip is None or 'x' in str(ip):
    return None
  return ip

def process_file(filepath, cursor):
  # /Users/matthewyu/Desktop/spotify-kpi-dashboard/spotify-extended-streaming-history
  total_records = 0
  records = []
  
  with open(filepath, 'r') as file:
    data = json.load(file)
    
    for entry in data:
      if entry['master_metadata_track_name'] is None:
        logging.debug(f"Skipping podcast entry at {entry['ts']}")
        continue
      # Add a record using a tuple
      records.append((
        entry['ts'],
        entry['platform'],
        entry['ms_played'],
        entry['conn_country'],
        sanitize_ip(entry['ip_addr']),
        entry['master_metadata_track_name'],
        entry['master_metadata_album_artist_name'],
        entry['master_metadata_album_album_name'],
        entry['spotify_track_uri'],
        entry['reason_start'],
        entry['reason_end'],
        entry['shuffle'],
        entry['skipped'],
        entry['offline'],
        entry['offline_timestamp'],
        entry['incognito_mode']
      ))
      total_records += 1
      
      if len(records) >= 1000:
        insert_streaming_history(records, cursor)
        records.clear()
        
    # Insert the leftover batches
    if records:
      insert_streaming_history(records, cursor)
      
  return total_records
        

def insert_streaming_history(records, cursor):
  """
  Batch insert streaming history records
  """
  execute_values(cursor, """
    INSERT INTO streaming_history 
      (ts, platform, ms_played, conn_country, ip_addr, track_name,
      artist_name, album_name, spotify_track_uri, reason_start,
      reason_end, shuffle, skipped, offline, offline_timestamp, incognito_mode)
      VALUES %s
  """
  , records)
  logging.debug(f"Inserted batch of {len(records)} records")
  
if __name__ == "__main__":
  file_pattern = '/Users/matthewyu/Desktop/spotify-kpi-dashboard/spotify-extended-streaming-history/Streaming_History_Audio_*.json'
  
  conn, cursor = create_conn()
  
  ## Use os module for environment variables
  client_id = os.getenv("client_id")
  client_secret = os.getenv("client_secret")
    
  try:
    create_tables(conn, cursor)
    import_all_files(file_pattern, conn, cursor)
    fetch_and_insert_tracks(conn, cursor, client_id, client_secret)
  finally:
    cursor.close()
    conn.close()