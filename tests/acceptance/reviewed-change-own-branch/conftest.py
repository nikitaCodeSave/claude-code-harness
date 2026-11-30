def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "headless: runs `claude -p` sessions on the subscription (minutes); "
        "deselect with -m 'not headless'",
    )
