"""Portable UUID column type.

SQLAlchemy's generic Uuid type renders as a column declared "UUID", which
SQLite treats with NUMERIC affinity: an all-digit hex string (like the seeded
admin id) is silently coerced to an integer and breaks result processing.
Use UUID(...) from this module instead of sqlalchemy.UUID: on SQLite it
stores CHAR(32) hex via a TypeDecorator, everywhere else it stays native.
"""
import uuid

import sqlalchemy as sa


class GUID(sa.TypeDecorator):
    """Stores UUIDs as 32-char hex strings (used as the SQLite variant)."""

    impl = sa.CHAR(32)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if not isinstance(value, uuid.UUID):
            value = uuid.UUID(str(value))
        return value.hex

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(str(value))


def UUID(as_uuid: bool = True):
    """Drop-in replacement for sqlalchemy.UUID(...) that is safe on SQLite."""
    return sa.Uuid(as_uuid=as_uuid).with_variant(GUID(), "sqlite")
