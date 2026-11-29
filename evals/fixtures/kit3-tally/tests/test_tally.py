from tally import minutes, total


def test_minutes():
    assert minutes("1:30") == 90


def test_total():
    rows = [{"client": "acme", "duration": "0:45"}, {"client": "acme", "duration": "1:15"}]
    assert total(rows) == {"acme": 120}
