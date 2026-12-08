from jobfeed.feed import load, search, dedupe, fresher_feed, is_fresher

JOBS = load()

def test_search_city_alias_and_case():
    r = search(JOBS, city="bangalore")
    assert r and all(j["city"] == "Bengaluru" for j in r)
    assert r == search(JOBS, city="BENGALURU")

def test_search_role_contains_case_insensitive():
    r = search(JOBS, city="Pune", role_contains="ANALYST")
    assert r and all("analyst" in j["title"].lower() and j["city"] == "Pune" for j in r)

def test_search_newest_first_and_fresher_only():
    r = search(JOBS)
    dates = [j["posted_on"] for j in r]
    assert dates == sorted(dates, reverse=True)
    assert all(is_fresher(j) for j in r)
    assert len(search(JOBS, fresher_only=False)) > len(r)

def test_search_no_filters_matches_fresher_feed():
    assert sorted(j["id"] for j in search(JOBS)) == sorted(j["id"] for j in fresher_feed(JOBS))

def test_dedupe_keeps_different_posts_with_same_title_city():
    a = {"company": "Saffron Media", "title": "Backend Engineer", "city": "Gurgaon", "url": "https://x/173", "experience": "5+ years"}
    b = {"company": "Saffron Media", "title": "Backend Engineer", "city": "Gurgaon", "url": "https://x/21", "experience": "0-1 years"}
    assert len(dedupe([a, b])) == 2

def test_dedupe_on_real_data_removes_only_tracking_copies():
    assert len(dedupe(JOBS)) == len(JOBS) - 25

def test_search_does_not_mutate_input():
    before = [dict(j) for j in JOBS]
    search(JOBS, city="pune")
    assert JOBS == before

def test_api():
    from app import app
    c = app.test_client()
    r = c.get("/jobs?city=Pune&q=analyst")
    assert r.status_code == 200
    body = r.get_json()
    assert body and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in body)
    assert c.get("/jobs?city=Atlantis").get_json() == []
