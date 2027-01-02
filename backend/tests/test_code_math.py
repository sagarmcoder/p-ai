import json

import pytest

from app.services.code_math import operation, solve

PRICES = ("prices", "prices\nrunning socks: 3 pack 18, 6 pack 30", 0)
FUND = ("Budget", "Budget\nSavings 500, goes to the emergency fund first\nEmergency fund is at 3,200, goal 6,000", 0)
CAR = ("Car savings", "Car savings\nTarget 14,000. Have 4,500 so far", 0)
TRIPS = [("Calgary trip", "Calgary trip\nMarch 20 to March 22", 0), ("Vancouver trip", "Vancouver trip\nFeb 12 to Feb 16", 0)]


def reply(*items):
    return json.dumps({"items": [dict(zip(("name", "line", "value", "count"), i)) for i in items]})


@pytest.mark.parametrize("question, kind", [
    ("Which pack is cheaper per pair?", "lowest"),
    ("Is my rent higher now than before?", "highest"),
    ("Which trip is sooner, Vancouver or Calgary?", "lowest"),
    ("How much do my phone and internet cost together?", "total"),
    ("When is Leo's birthday?", None),
    ("How long does the curry simmer?", None),
])
def test_only_number_questions_go_to_code(question, kind):
    assert operation(question) == kind


def test_price_per_piece():
    line = "running socks: 3 pack 18, 6 pack 30"
    answer, how = solve("Which pack of running socks is cheaper per pair?",
                        reply(("3 pack", line, "18", 3), ("6 pack", line, "30", 6)), [PRICES])
    assert answer.startswith("6 pack is cheaper.")
    assert "5 each" in answer and "6 each" in answer


def test_the_bigger_amount_wins():
    answer, _ = solve("Do I have more in my emergency fund or in my car savings?",
                      reply(("Emergency fund", "Emergency fund is at 3,200, goal 6,000", "3,200", 1),
                            ("Car savings", "Have 4,500 so far", "4,500", 1)), [FUND, CAR])
    assert answer.startswith("Car savings is more.")


def test_dates_are_sorted_by_the_calendar():
    answer, _ = solve("Which trip is sooner, Vancouver or Calgary?",
                      reply(("Calgary trip", "March 20 to March 22", "March 20 to March 22", 1),
                            ("Vancouver trip", "Feb 12 to Feb 16", "Feb 12 to Feb 16", 1)), TRIPS)
    assert answer.startswith("Vancouver trip is sooner.")


def test_made_up_amounts_and_broken_replies_are_not_used():
    line = "Have 4,500 so far"
    question = "Do I have more in my emergency fund or in my car savings?"
    assert solve(question, reply(("Car savings", line, "4,500", 1), ("Emergency fund", "has 9,000", "9,000", 1)), [FUND, CAR])[0] is None
    assert solve(question, "not json", [CAR])[0] is None
    assert solve(question, '{"items": [{"name": "Car"}]}', [CAR])[0] is None


def test_a_total():
    notes = [("Phone plan", "Phone plan\n45 a month", 0), ("Internet", "Internet\n70 a month", 0)]
    answer, _ = solve("How much do my phone and internet cost together?",
                      reply(("Phone", "45 a month", "45", 1), ("Internet", "70 a month", "70", 1)), notes)
    assert answer.startswith("The total is 115.")


def test_the_same_bill_in_two_notes_counts_once():
    notes = [("Phone plan", "Phone plan\n45 a month", 0), ("Internet", "Internet\n70 a month", 0),
             ("Budget", "Budget\nPhone 45", 0)]
    answer, _ = solve("How much do my phone and internet cost together?",
                      reply(("Phone plan", "45 a month", "45", 1), ("Internet", "70 a month", "70", 1),
                            ("Budget - Phone", "Phone 45", "45", 1)), notes)
    assert answer.startswith("The total is 115.")
