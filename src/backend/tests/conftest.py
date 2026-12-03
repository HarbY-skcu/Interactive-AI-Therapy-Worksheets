pytest_plugins = [
    "backend.tests.fixtures.api.login_router_fixtures",
    "backend.tests.fixtures.api.make_account_router_fixtures",
    "backend.tests.fixtures.integration.async_postgres_db_fixtures",
    "backend.tests.fixtures.integration.json_logger_fixtures",
    "backend.tests.fixtures.shared.db_containers",
]
