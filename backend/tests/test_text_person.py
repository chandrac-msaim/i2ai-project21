from app.services.text_person import to_third_person


def test_second_person_becomes_third_person():
    text = ("This draft is your required core courses plus electives.\n"
            "- Applied NLP is suggested because it matches your interest in NLP. Few seats are left, so register early.\n"
            "- Cloud is an elective added by you.")
    out = to_third_person(text)
    assert "your" not in out.lower().replace("the student's", "") and " you" not in out
    assert "the student's required core courses" in out and "matches the student's interest in NLP" in out
    assert "so the student should register early" in out and "added by the student" in out


def test_bullet_that_starts_with_the_pronoun_is_capitalised():
    assert to_third_person("- Your week is full.") == "- The student's week is full."


def test_empty_text_is_unchanged():
    assert to_third_person(None) is None and to_third_person("") == ""
