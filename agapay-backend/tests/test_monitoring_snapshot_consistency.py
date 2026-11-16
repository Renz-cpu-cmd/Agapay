"""A packet committed between snapshot queries must not mix two observations."""
from datetime import timedelta

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import Settings
from app.migrations import upgrade
from app.models import Station, Telemetry, utc_now
from app.services.monitoring_service import _Prefetch, monitoring_snapshot


@pytest.mark.parametrize("next_quality", ["valid", "invalid"])
def test_sqlite_snapshot_is_consistent_during_concurrent_ingestion(tmp_path, monkeypatch, next_quality):
    bind = create_engine('sqlite:///' + (tmp_path / 'snapshot.sqlite3').as_posix())
    upgrade(bind)
    with bind.connect() as connection:
        assert connection.exec_driver_sql('PRAGMA journal_mode=WAL').scalar() == 'wal'
    factory = sessionmaker(bind=bind, expire_on_commit=False)
    at = utc_now()
    settings = Settings(_env_file=None, mqtt_enabled=False, rain_gauge_enabled=False,
                        rain_gauge_store_path=str(tmp_path / 'rain.sqlite3'))

    def packet(sequence, quality):
        measured = at - timedelta(seconds=3 - sequence)
        return Telemetry(station_id='SNAPSHOT_TEST', sequence_no=sequence,
                         boot_id='snapshot-test', boot_sequence=1,
                         measured_at=measured, received_at=measured, recorded_at=measured,
                         eligible_for_current=True, disposition='current',
                         sensor_quality=quality, water_depth_cm=sequence * 10 if quality == 'valid' else None,
                         device_uptime_ms=sequence * 1000)

    with factory() as writer:
        writer.add(Station(station_id='SNAPSHOT_TEST', station_name='Concurrent snapshot', last_ping=at))
        writer.commit()
        writer.add(packet(1, 'valid'))
        writer.commit()

    original = _Prefetch._top
    committed = []

    def commit_between_queries(self, db, model, filters, order, limit):
        rows = original(self, db, model, filters, order, limit)
        if model is Telemetry and not committed:
            # A separate real connection commits after the chart/latest query,
            # before the latest-valid/heartbeat queries. WAL permits that commit.
            with factory() as writer:
                writer.add(packet(2, next_quality))
                writer.commit()
            committed.append(True)
        return rows

    monkeypatch.setattr(_Prefetch, '_top', commit_between_queries)
    try:
        with factory() as reader:
            first = monitoring_snapshot(reader, stale_after_seconds=30, history_limit=5,
                                        now=at, settings=settings, station_ids=['SNAPSHOT_TEST']).stations[0]
        assert committed
        assert first.latest_depth_cm == first.current_depth_cm == 10
        assert first.depth_fresh and first.depth_status == 'fresh'
        with factory() as reader:
            second = monitoring_snapshot(reader, stale_after_seconds=30, history_limit=5,
                                         now=at, settings=settings, station_ids=['SNAPSHOT_TEST']).stations[0]
        if next_quality == 'valid':
            assert second.latest_depth_cm == second.current_depth_cm == 20
            assert second.depth_fresh
        else:
            assert second.latest_depth_cm is None and second.current_depth_cm == 10
            assert not second.depth_fresh and second.depth_status == 'retained'
    finally:
        bind.dispose()
