def test_phase1_ws_emits_job_updated_event_shape(ws_client):
    event = ws_client.receive_json()
    assert event["type"] == "job.updated"
