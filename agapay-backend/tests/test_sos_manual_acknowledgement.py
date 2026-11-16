"""External rescue arrangements need one audited admin readiness assertion, not a roster."""
import hashlib
from sqlalchemy import select
from app.database import SessionLocal
from app.identity_models import MutationAudit
from app.services.sos_acknowledgement import ACTION, payload_digest
from app.sos_schemas import SosCreate
from app.routers import sos as router
from test_accounts import staff, reset_accounts
from test_sos import payload, resident


def test_admin_confirms_ready_without_internal_officer_or_drill_policy(client, resident):
    admin=staff(client);officer=staff(client,'officer')
    data=payload();item=client.post('/api/sos',headers=resident,json=data).json();url=f'/api/sos/{item["id"]}'
    body={'status':'ACKNOWLEDGED','expected_version':1,'officer_ready_confirmed':True}
    assert not item['officer_ready_confirmed'] and not item['has_response_drill']
    assert client.patch(url,headers=resident,json=body).status_code==403
    assert client.patch(url,headers=officer,json=body).status_code==403
    ready=client.patch(url,headers=admin,json=body)
    assert ready.status_code==200
    value=ready.json();assert value['status']=='ACKNOWLEDGED' and value['officer_ready_confirmed']
    assert value['officer_ready_confirmed_by'] and value['officer_ready_confirmed_at'].endswith('Z')
    assert not value['has_response_drill']
    assert client.patch(url,headers=admin,json=body).json()==value
    assert client.get(url,headers=resident).json()==value
    assert client.get('/api/sos',headers=resident).json()['items'][0]==value
    assert client.post('/api/sos/receipt',headers=resident,json=data).json()['item']==value
    with SessionLocal() as db:
        events=list(db.scalars(select(MutationAudit).where(MutationAudit.action==ACTION)))
        assert len(events)==1 and events[0].after['request_id']==value['request_id']
        assert events[0].after['officer_ready_confirmed'] is True


def test_earlier_review_acknowledgement_is_never_relabelled_as_officer_ready(client,resident):
    admin=staff(client);officer=staff(client,'officer')
    item=client.post('/api/sos',headers=resident,json=payload()).json();url=f'/api/sos/{item["id"]}'
    old=client.patch(url,headers=officer,json={'status':'ACKNOWLEDGED','expected_version':1}).json()
    assert not old['officer_ready_confirmed'] and old['officer_ready_confirmed_at'] is None
    assert not client.get(url,headers=resident).json()['officer_ready_confirmed']
    updated=client.patch(url,headers=admin,json={'status':'ACKNOWLEDGED','expected_version':2,'officer_ready_confirmed':True}).json()
    assert updated['officer_ready_confirmed'] and updated['version']==3
    assert updated['acknowledged_at']==old['acknowledged_at']
    assert updated['acknowledged_by_name']==old['acknowledged_by_name']


def test_stale_confirmation_and_wrong_transition_never_create_readiness(client,resident):
    admin=staff(client);item=client.post('/api/sos',headers=resident,json=payload()).json();url=f'/api/sos/{item["id"]}'
    assert client.patch(url,headers=admin,json={'status':'ACKNOWLEDGED','expected_version':99,'officer_ready_confirmed':True}).status_code==409
    assert client.patch(url,headers=admin,json={'status':'RESOLVED','expected_version':1,'officer_ready_confirmed':True}).status_code==422
    value=client.get(url,headers=resident).json();assert value['version']==1 and not value['officer_ready_confirmed']
    with SessionLocal() as db:assert not db.scalar(select(MutationAudit).where(MutationAudit.action==ACTION))


def test_resident_mode_is_explicit_and_practice_server_rejects_it(client,resident,monkeypatch):
    data={**payload(),'request_mode':'resident'}
    assert client.post('/api/sos',headers=resident,json=data).status_code==422
    settings=router.get_settings().model_copy(update={'sos_practice_only':False})
    monkeypatch.setattr(router,'get_settings',lambda:settings)
    assert not client.get('/api/sos',headers=resident).json()['practice_only']
    item=client.post('/api/sos',headers=resident,json=data).json();assert item['practice'] is False
    admin=staff(client);officer=staff(client,'officer');url=f'/api/sos/{item["id"]}'
    body={'status':'ACKNOWLEDGED','expected_version':1}
    assert client.patch(url,headers=officer,json=body).status_code==403
    assert client.patch(url,headers=admin,json=body).status_code==422
    assert client.patch(url,headers=admin,json={**body,'officer_ready_confirmed':True}).json()['officer_ready_confirmed']
    # Existing/outbox requests without the new intent retain their practice identity.
    old=client.post('/api/sos',headers=resident,json=payload()).json();assert old['practice'] is True


def test_practice_payload_hash_matches_the_prechange_receipt_format():
    old='{"request_id":"11111111-1111-4111-8111-111111111111","location":"Bench","message":"","latitude":null,"longitude":null,"location_source":"manual","accuracy_m":null,"location_recorded_at":null}'
    model=SosCreate.model_validate_json(old)
    assert payload_digest(model)==hashlib.sha256(old.encode()).hexdigest()
    real=model.model_copy(update={'request_mode':'resident'})
    assert payload_digest(real)!=payload_digest(model)
