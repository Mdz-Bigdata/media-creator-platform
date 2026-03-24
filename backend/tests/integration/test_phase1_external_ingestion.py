import pytest


@pytest.mark.external

def test_local_upload_acceptance_flow(external_client, sample_video_file):
    with sample_video_file.open("rb") as handle:
        response = external_client.post(
            "/api/v1/ingestion/upload-file",
            files={"file": (sample_video_file.name, handle, "video/mp4")},
        )
    assert response.status_code == 200
