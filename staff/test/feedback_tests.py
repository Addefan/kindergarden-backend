import pytest


def test_get_feedbacks(api_client, specialist_auth_kwargs):
    response_get = api_client.get("/api/v1/feedback/", **specialist_auth_kwargs)
    assert response_get.status_code == 200


def test_create_feedback(api_client, specialist_auth_kwargs, specialist, child):
    child = child
    specialist = specialist

    data_post = {"author": specialist.id, "is_internal": True, "child": child.id, "text": "all is good"}
    response_post = api_client.post("/api/v1/feedback/", data=data_post, format="json", **specialist_auth_kwargs)
    assert response_post.status_code == 201
    feedback_id = response_post.json()["id"]
    return feedback_id


def test_get_by_id(api_client, specialist_auth_kwargs, feedback):
    feedback_id = feedback
    response_get = api_client.get(f"/api/v1/feedback/{feedback_id}/", **specialist_auth_kwargs)
    assert response_get.status_code == 200


def test_update_feedback(api_client, specialist_auth_kwargs, feedback, child, specialist):
    child = child
    specialist = specialist
    feedback_id = feedback

    data_put = {"author": specialist.id, "is_internal": True, "child": child.id, "text": "all is so so"}
    response_put = api_client.put(
        f"/api/v1/feedback/{feedback_id}/", data=data_put, format="json", **specialist_auth_kwargs
    )
    assert response_put.status_code == 200


def test_update_patch_feedback(api_client, specialist_auth_kwargs, feedback):
    feedback_id = feedback

    data_patch = {"text": "updated feedback"}
    response_patch = api_client.patch(
        f"/api/v1/feedback/{feedback_id}/", data=data_patch, format="json", **specialist_auth_kwargs
    )
    assert response_patch.status_code == 200


def test_delete_feedback(api_client, specialist_auth_kwargs, feedback):
    feedback_id = feedback
    response_delete = api_client.delete(f"/api/v1/feedback/{feedback_id}/", **specialist_auth_kwargs)
    assert response_delete.status_code == 204
