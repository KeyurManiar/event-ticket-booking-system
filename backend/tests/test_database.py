from sqlalchemy import text


def test_database_connection(db_session):
    result = db_session.execute(text("SELECT 1"))

    assert result.scalar_one() == 1


def test_uses_isolated_database(db_session):
    result = db_session.execute(
        text("SELECT current_database()")
    )

    assert result.scalar_one() == "eventora_test_db"