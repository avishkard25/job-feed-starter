"""HTTP API: GET /jobs?city=Pune&q=analyst  ->  JSON list, newest first."""
import os
from flask import Flask, jsonify, request
from jobfeed.feed import load, search

app = Flask(__name__)
JOBS = load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "jobs.json"))

@app.get("/")
def index():
    return jsonify(ok=True, try_="/jobs?city=Pune&q=analyst")

@app.get("/jobs")
def jobs():
    fresher_only = request.args.get("fresher_only", "true").lower() not in {"false", "0", "no"}
    results = search(JOBS, city=request.args.get("city"), role_contains=request.args.get("q"), fresher_only=fresher_only)
    resp = jsonify(results)
    resp.headers["Access-Control-Allow-Origin"] = "*"
    return resp

if __name__ == "__main__":
    app.run(port=int(os.environ.get("PORT", 8000)), debug=True)
