from app.logic import normalise, is_public, verify

def test_normalise():
    assert normalise("www.Example.com/a")[0] == "example.com"

def test_private_blocked():
    assert not is_public("http://127.0.0.1") and not is_public("file:///etc/passwd")

def run(ids):
    return verify({"fit": "Fit", "confidence": 90, "fit_score": 70,
                   "claims": [{"support": "Supported", "signal_ids": ids}]},
                  [{"id": i, "ok": True} for i in ("home", "careers", "news")])

def test_fake_citation():
    v = run(["x"])
    assert v["fit"] == "Needs review" and v["claims"][0]["support"] == "Not established"

def test_same_origin_counts_once():
    assert run(["home", "careers"])["confidence"] == 50
    assert run(["home", "news"])["confidence"] == 80
