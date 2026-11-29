from threading import Thread

import pytest
from werkzeug.serving import make_server

from sct import create_app
from sct.data.db import get_db, init_database


@pytest.fixture
def app(tmp_path):
    test_app = create_app({"TESTING": True, "DATABASE": tmp_path / "selenium.sqlite3"})
    with test_app.app_context():
        init_database(get_db())
    return test_app


@pytest.fixture
def base_url(app):
    with make_server("127.0.0.1", 0, app, threaded=True) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            worker.join()


@pytest.fixture
def browser(base_url):
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options

    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1365,900")
    options.page_load_strategy = "eager"

    with webdriver.Chrome(options=options) as driver:
        driver.set_page_load_timeout(25)
        yield driver
