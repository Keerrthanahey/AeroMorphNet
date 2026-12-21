import glob
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# Isolate tests from the development database before importing the app.
os.environ["DATABASE_URL"] = "sqlite:///./test_aeromorphnet.db"


def _hydrate_torch_libs() -> None:
    """Force-hydrate torch native DLLs on Windows.

    When the virtualenv lives inside a OneDrive folder, large DLLs can be kept
    as cloud-only placeholders; ``LoadLibrary`` then fails with WinError 1114
    (DLL initialization routine failed). Reading the files forces hydration so
    the optional PyTorch path loads reliably during tests. No-op elsewhere.
    """
    if os.name != "nt":
        return
    site = Path(sys.executable).resolve().parents[1] / "Lib" / "site-packages" / "torch" / "lib"
    if not site.exists():
        return
    for f in glob.glob(str(site / "**" / "*"), recursive=True):
        if Path(f).is_file():
            try:
                with open(f, "rb") as fh:
                    fh.read()
            except OSError:
                pass


_hydrate_torch_libs()

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.db import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def _database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c
