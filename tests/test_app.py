from app import app


def ask(*questions):
    messages = [{"role": "user", "content": q} for q in questions]
    return app.test_client().post("/api/chat", json={"messages": messages})


def test_home_page():
    assert app.test_client().get("/").status_code == 200


def test_fee():
    assert "950,000" in ask("bsccsit fee").get_json()["reply"]


def test_follow_up_keeps_program():
    reply = ask("BCA semester 1 subjects", "semester 2 subjects").get_json()["reply"]
    assert "BCA, semester 2" in reply


def test_empty_question():
    assert ask("   ").status_code == 400


def test_too_large():
    assert ask("a" * 100_000).status_code == 413


def test_principal():
    assert "Shusam" in ask("Who is the principal?").get_json()["reply"]


def test_location_is_only_the_address():
    reply = ask("where is the college").get_json()["reply"]
    assert "New Baneshwor" in reply and "Phone" not in reply


def test_thanks_does_not_hide_the_question():
    assert "650,000" in ask("thanks, bca fee").get_json()["reply"]
