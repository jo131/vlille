import json, time, logging
from datetime import datetime, timezone
import duckdb, requests

RACINE = "https://media.ilevia.fr/opendata/gbfs.json"
DB = "data/vlille.duckdb"
PERIODE = 300            # secondes entre deux collectes (5 min)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

def urls_feeds():
    """Relit le sommaire GBFS ; gère GBFS 3.x (data.feeds) et 2.x (data.<langue>.feeds)."""
    r = requests.get(RACINE, timeout=10)
    r.raise_for_status()
    data = r.json()["data"]
    if "feeds" in data:                                   # 3.x
        feeds = data["feeds"]
    else:                                                 # 2.x : n'importe quelle clé de langue
        feeds = next((v["feeds"] for v in data.values()
                      if isinstance(v, dict) and "feeds" in v), None)
    if feeds is None:
        raise ValueError(f"structure GBFS inconnue, clés : {list(data.keys())}")
    return {f["name"]: f["url"] for f in feeds}

def init(con):
    con.execute("""
        CREATE TABLE IF NOT EXISTS bronze_status (
            collected_at TIMESTAMP, payload JSON);
        CREATE TABLE IF NOT EXISTS bronze_info (
            collected_at TIMESTAMP, payload JSON);
        CREATE TABLE IF NOT EXISTS silver_status (
            collected_at TIMESTAMP, station_id VARCHAR,
            bikes INTEGER, docks INTEGER,
            is_renting BOOLEAN, is_returning BOOLEAN, last_reported BIGINT);
    """)

def collecter(con, urls, info=False):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    nom = "station_information" if info else "station_status"
    brut = requests.get(urls[nom], timeout=10).json()
    # 1) données brutes, telles quelles (on pourra tout retraiter)
    con.execute(f"INSERT INTO bronze_{'info' if info else 'status'} VALUES (?, ?)",
                [now, json.dumps(brut)])
    if info:
        return 0
    # 2) version nettoyée : une ligne par station et par instant
    lignes = []
    for s in brut["data"]["stations"]:
        lignes.append((
            now, s["station_id"],
            s.get("num_bikes_available", s.get("num_vehicles_available")),
            s.get("num_docks_available"),
            s.get("is_renting"), s.get("is_returning"), s.get("last_reported")))
    con.executemany("INSERT INTO silver_status VALUES (?,?,?,?,?,?,?)", lignes)
    return len(lignes)

if __name__ == "__main__":
    import os; os.makedirs("data", exist_ok=True)
    with duckdb.connect(DB) as con:
        init(con)
    dernier_info = 0
    while True:
        try:
            urls = urls_feeds()
            with duckdb.connect(DB) as con:          # ouverte seulement pendant l'écriture
                if time.time() - dernier_info > 86400:
                    collecter(con, urls, info=True)
                    dernier_info = time.time()
                n = collecter(con, urls)
            logging.info("%d stations collectées", n)
        except Exception as e:
            logging.warning("échec de collecte : %s", e)
        time.sleep(PERIODE)