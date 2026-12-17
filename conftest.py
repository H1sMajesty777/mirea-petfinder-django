import pytest
from django.core.management import call_command

from db.import_json import import_sample


@pytest.fixture
def imported_sample(db, tmp_path):
    source = tmp_path / "legacy.sqlite3"
    import_sample(target=source)
    call_command("import_legacy", source=source, verbosity=0)
    return source
