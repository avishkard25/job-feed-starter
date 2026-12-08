# job-feed-starter

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed and exposes `search(...)`.

**Live API:** https://job-feed-starter-tvns.onrender.com/jobs?city=Pune&q=analyst. It's on Render's free tier, so the first request after the server sleeps can take about 30 seconds.

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
pytest -q                      # 11 passed
python app.py                  # http://localhost:8000/jobs?city=Pune&q=analyst
```

`GET /jobs` takes these query params: `city` (aliases and any case: bangalore → Bengaluru), `q` (part of the title, any case), and `fresher_only` (default `true`). It returns a JSON array sorted newest first.

Deploy: `render.yaml` is included (Render → New → Blueprint), start command `gunicorn app:app`.
See `NOTES.md` for what broke and what changed.
