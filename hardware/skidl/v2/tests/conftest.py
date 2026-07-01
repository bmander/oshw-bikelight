"""Reset the SKiDL default circuit before every test so blocks build in isolation."""
import util  # noqa: F401  (sets sys.path + KiCad/tool setup)
import skidl
import pytest


@pytest.fixture(autouse=True)
def _fresh_circuit():
    skidl.reset()
    yield
