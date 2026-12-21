"""The dashboard itself, run headless on the real data. Run with `python tests/test_app.py` (or `pytest tests/`)."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parent.parent / "app.py"


def test_outage_one_hour_short_of_7_days_gives_length_as_the_reason():
    # 167 hours rounds to "7.0 days", which used to fall through to the "wasn't producing much" reason
    at = AppTest.from_file(str(APP), default_timeout=300).run()
    pick = at.selectbox[0]
    pick.select_index(next(i for i, name in enumerate(pick.options) if "PICKERINGA-G1" in name and "2020-09-06" in name))
    at.run()
    assert not at.exception
    assert any("it lasted 6.9 days, under the 7-day minimum" in m.value for m in at.markdown)


if __name__ == "__main__":
    test_outage_one_hour_short_of_7_days_gives_length_as_the_reason()
    print("1 passed")
