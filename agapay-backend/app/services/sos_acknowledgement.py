"""Manual officer-readiness assertions, separate from historical review ACKs.

Use the existing append-only audit ledger: no schema or historical-row rewrite.
The record attests what the admin confirmed, not an automatic/verified dispatch.
"""
from sqlalchemy import select
from app.identity_models import MutationAudit
from app.sos_response_models import SosDrillResponse
from app.sos_schemas import SosRead

ACTION = 'external_officer_ready_confirmed'


def payload_digest(payload):
    import hashlib
    # Preserve exact payload hashes for existing practice receipts/outboxes.
    excluded = {'request_mode'} if payload.request_mode == 'practice' else set()
    return hashlib.sha256(payload.model_dump_json(exclude=excluded).encode()).hexdigest()


def read_many(db, items):
    items = list(items)
    if not items:
        return []
    ids = {str(item.id) for item in items}
    events = {}
    for event in db.scalars(select(MutationAudit).where(
            MutationAudit.subject_type == 'sos', MutationAudit.subject_id.in_(ids),
            MutationAudit.action == ACTION).order_by(MutationAudit.id)):
        events[event.subject_id] = event
    drills = set(db.scalars(select(SosDrillResponse.sos_id).where(
        SosDrillResponse.sos_id.in_([item.id for item in items]))))
    result = []
    for item in items:
        event = events.get(str(item.id))
        confirmed = bool(event and event.after.get('request_id') == item.request_id
                         and event.after.get('officer_ready_confirmed') is True
                         and item.status in ('ACKNOWLEDGED', 'RESOLVED'))
        value = SosRead.model_validate(item)
        value.officer_ready_confirmed = confirmed
        value.officer_ready_confirmed_by = event.actor_label if confirmed else None
        value.officer_ready_confirmed_at = SosRead.utc_dates(event.created_at) if confirmed else None
        value.has_response_drill = item.id in drills
        result.append(value)
    return result


def read_one(db, item):
    return read_many(db, [item])[0]
