from testing_system.services import import_json


def test_import_test_from_json(client, user_for_specialist_creation):
    """Import test from old testing system in json"""

    client.force_login(user=user_for_specialist_creation)

    test_json = {
        "name": "test name",
        "description": "description",
        "questions": [{"name": "question name", "type": 0, "answers": [{"value": "answer for question"}]}],
    }
    is_load = import_json(test_json, user_for_specialist_creation)

    assert is_load is True
