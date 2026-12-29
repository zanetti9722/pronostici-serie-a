import json, os, datetime, urllib.request

URL = "https://api.football-data.org/v4/competitions/SA/matches"

def scarica(query=""):
    req = urllib.request.Request(URL + query, headers={"X-Auth-Token": os.environ["FOOTBALL_TOKEN"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["matches"]

def nome(t):
    return t.get("shortName") or t.get("name")

def riduci(m):
    s = m["score"]
    ft, ht = s.get("fullTime") or {}, s.get("halfTime") or {}
    return {"d": m["utcDate"], "h": nome(m["homeTeam"]), "a": nome(m["awayTeam"]),
            "s": m["status"], "fh": ft.get("home"), "fa": ft.get("away"),
            "ph": ht.get("home"), "pa": ht.get("away")}

attuale = scarica()
anno = int(attuale[0]["season"]["startDate"][:4])
try:
    vecchie = [riduci(m) for m in scarica(f"?season={anno - 1}") if m["status"] == "FINISHED"]
except Exception as e:
    print("Stagione precedente non disponibile:", e)
    vecchie = []

nuovi = {"partite": [riduci(m) for m in attuale if m["homeTeam"].get("name")], "vecchie": vecchie}
try:
    with open("data.json", encoding="utf-8") as f:
        prima = json.load(f)
except FileNotFoundError:
    prima = {}

if any(prima.get(k) != v for k, v in nuovi.items()):
    nuovi["aggiornato"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(nuovi, f, ensure_ascii=False)
