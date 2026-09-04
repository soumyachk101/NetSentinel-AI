"""Database configuration and session management (Re-export shim).

Canonical implementation has moved to `db/session.py`.
This module re-exports all symbols for backwards compatibility.
"""

from db.session import (
    Base,
    DatabaseManager,
    get_db,
    init_db,
)

__all__ = [
    "Base",
    "DatabaseManager",
    "get_db",
    "init_db",
]
