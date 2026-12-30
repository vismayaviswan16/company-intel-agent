from app.logic import normalise, is_public, verify

def test_normalise():
    assert normalise("www.Example.com/a")[0] == "example.com"

def test_private_blocked():
    assert not is_public("http://127.0.0.1") and not is_public("file:///etc/passwd")

QUOTE = "hiring data entry clerks"

def run(ids):
    return verify({"fit": "Fit", "confidence": 90, "fit_score": 70,
                   "claims": [{"support": "Supported", "signal_ids": ids, "quote": QUOTE}]},
                  [{"id": i, "ok": True, "text": "We are " + QUOTE} for i in ("home", "careers", "news")])

def test_fake_citation():
    v = run(["x"])
    assert v["fit"] == "Needs review" and v["claims"][0]["support"] == "Not established"

def test_same_origin_counts_once():
    assert run(["home", "careers"])["confidence"] == 50
    assert run(["home", "news"])["confidence"] == 80
    
def test_invented_quote_rejected():
    v = verify({"fit": "Fit", "confidence": 95, "claims": [{"support": "Supported",
                "signal_ids": ["home"], "quote": "500 data entry clerks"}]},
               [{"id": "home", "ok": True, "text": "We sell shoes."}])
    assert v["claims"][0]["support"] == "Not established" and v["confidence"] == 0
