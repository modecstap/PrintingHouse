"""CLI entry: waits for the database and starts the API server.
"""

import asyncio
import os
import sys

from backend.auth import (
    AdminSeedConfigError,
    AuthConfig,
    MissingJwtSecret,
    seed_admin_if_empty,
)
from backend.server.app import serve
from backend.server.server_config import ServerConfig
from backend.storage.database import Database, DatabaseConfigError
from backend.storage.db_config import DBConfig
from backend.storage.user.repository import SqlUserRepository


__all__ = [
    "main",
    "wait_for_database",
    "start_server",
]

async def main() -> None:
    """Handles main.
    """
    try:
        database = await wait_for_database()
        await start_server(database)
    except (MissingJwtSecret, AdminSeedConfigError, DatabaseConfigError) as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)


async def wait_for_database() -> Database:
    """Waits until Postgres accepts connections and returns the shared ``Database``.

    :return: the connected database handle used for seeding and the API.
    """
    config = DBConfig.from_env()
    database = Database(config)
    await database.wait_for_connection()
    return database


async def start_server(database: Database) -> None:
    """Handles start server.

    :param database: engine and session factory built during the wait step.
    """
    auth_config = AuthConfig.from_env()
    with database.session_factory() as session:
        seed_admin_if_empty(
            SqlUserRepository(session),
            os.getenv("ADMIN_USERNAME"),
            os.getenv("ADMIN_PASSWORD"),
        )
        session.commit()
    server_config = ServerConfig(
        host=os.getenv("SERVER_HOST", "localhost"),
        port=int(os.getenv("SERVER_PORT", "8080")),
    )
    await serve(server_config, auth_config=auth_config, database=database)


if __name__ == "__main__":
    asyncio.run(main())