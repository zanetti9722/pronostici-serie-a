import json, os, time, datetime, urllib.request

URL = "https://api.football-data.org/v4/competitions/{}/matches"
LEGHE = ["SA", "PL", "PD", "FL1", "BL1"]

def scarica(lega, query=""):
    time.sleep(7)  # limite di richieste al minuto
    req = urllib.request.Request(URL.format(lega) + query, headers={"X-Auth-Token": os.environ["FOOTBALL_TOKEN"]})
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

try:
    with open("data.json", encoding="utf-8") as f:
        prima = json.load(f)
except FileNotFoundError:
    prima = {}

leghe = dict(prima.get("leghe", {}))
errori = []
for lega in LEGHE:
    try:
        attuale = scarica(lega)
    except Exception as e:
        errori.append(f"{lega}: {e}")
        continue
    anno = int(attuale[0]["season"]["startDate"][:4])
    try:
        vecchie = [riduci(m) for m in scarica(lega, f"?season={anno - 1}") if m["status"] == "FINISHED"]
    except Exception as e:
        print(lega, "stagione precedente non disponibile:", e)
        vecchie = leghe.get(lega, {}).get("vecchie", [])
    leghe[lega] = {"partite": [riduci(m) for m in attuale if m["homeTeam"].get("name")], "vecchie": vecchie}

if not leghe or len(errori) == len(LEGHE):
    raise SystemExit("Nessun dato scaricato: " + "; ".join(errori))
for e in errori:
    print("Errore", e)

if leghe != prima.get("leghe"):
    adesso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump({"leghe": leghe, "aggiornato": adesso}, f, ensure_ascii=False)
