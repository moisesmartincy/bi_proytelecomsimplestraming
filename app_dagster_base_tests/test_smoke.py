from app_dagster_base.definitions import defs


def test_definitions_load() -> None:
    assert defs is not None
