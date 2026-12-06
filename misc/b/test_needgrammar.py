"""Checks that the code does what the framework says. Run: python3 test_needgrammar.py"""
from needgrammar import (Body, Do, Need, Ref, Show, Side, Statement, SCENES, allowed_grounds, problems, reason,
                         reasons, render, render_do, render_show, statements, unmixed)

M, CO, AU, CL = Ref.MYSELF, Ref.COLLECTIVE, Ref.AUTHORITY, Ref.CLOSE


def test_normal_form_wording():
    s = unmixed(Need.THIRST)
    assert render_do(s.do) == ("I desire to drink. I drink because I do not desire lack of health, "
                               "which would come to me for a reason imposed by my body.")
    d = Do(Need.THIRST, CL, reason(CL, Body.MINE))
    assert render_do(d).startswith("Someone close desires me to drink. I drink because I do not desire lack of health,")
    sh = Show(Need.THIRST, False, CO, CO, reason(CO, Body.MINE))
    assert render_show(sh).startswith("The collective desires me to show the collective no drinking. "
                                      "I show the collective no drinking because")


def test_every_reason_ends_in_a_body():
    bad = Statement(Do(Need.THIRST, M, reason(AU)), Show(Need.THIRST, True, M, M, reason(Body.MINE)))
    assert any("not grounded" in p for p in problems(bad))
    for n in Need:
        for r in reasons(n, max_refs=2):
            assert r.grounded


def test_thirst_is_grounded_only_in_my_body():
    assert allowed_grounds(Need.THIRST) == (Body.MINE,)
    bad = Statement(Do(Need.THIRST, M, reason(Body.ANOTHERS)), Show(Need.THIRST, True, M, M, reason(Body.MINE)))
    assert any("cannot be grounded in another's body" in p for p in problems(bad))


def test_grooming_can_be_grounded_in_anothers_body_without_a_partner():
    s = Statement(Do(Need.GROOMING, M, reason(Body.ANOTHERS)), Show(Need.GROOMING, True, M, M, reason(Body.MINE)))
    assert problems(s) == []


def test_sexual_need_requires_the_others_statement():
    alone = Statement(Do(Need.SEXUAL, M, reason(Body.MINE)), Show(Need.SEXUAL, True, M, M, reason(Body.MINE)))
    assert any("other person's statement" in p for p in problems(alone))
    assert problems(SCENES["the village road"]) == []
    assert "The other desires to have sex." in render(SCENES["the village road"])


def test_doing_and_showing_are_different_kinds():
    assert Do is not Show
    assert not hasattr(Do(Need.THIRST, M, reason(Body.MINE)), "audience")     # doing has no audience
    assert hasattr(Show(Need.THIRST, True, CO, M, reason(Body.MINE)), "audience")


def test_unmixed():
    for n in Need:
        assert unmixed(n).unmixed and unmixed(n).departures() == []
    assert not SCENES["the fast"].unmixed
    assert "what is shown differs from what is done" in SCENES["the fast"].departures()


def test_scenes_are_well_formed():
    for name, s in SCENES.items():
        assert problems(s) == [], (name, problems(s))


def test_counts_grow_downward():
    counts = [sum(1 for _ in statements(n)) for n in (Need.THIRST, Need.NUTRITION, Need.GROOMING)]
    assert counts[0] < counts[1] == counts[2]


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print("ok  ", t.__name__)
    print(f"{len(tests)} checks passed")
