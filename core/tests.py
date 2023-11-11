from rest_framework import status


class BaseTestRetrieveView:
    def base_test_retrieve(self, api_client, auth_kwargs, url, test_object, checking_field):
        response = api_client.get(url, **auth_kwargs)

        assert response.status_code == status.HTTP_200_OK
        assert response.json()[checking_field] == getattr(test_object, checking_field)


class BaseTestListView:
    def base_test_list(self, api_client, auth_kwargs, url):
        response = api_client.get(url, **auth_kwargs)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) > 0


class BaseTestCreateView:
    def base_test_create(self, api_client, auth_kwargs, url, data):
        response = api_client.post(url, data=data, **auth_kwargs)

        assert response.status_code == status.HTTP_201_CREATED, response.content


class BaseTestUpdateView:
    def base_test_update(self, api_client, auth_kwargs, url, test_object, data, checking_field):
        response = api_client.put(url, data=data, **auth_kwargs)

        assert response.status_code == status.HTTP_200_OK
        test_object.refresh_from_db()
        assert getattr(test_object, checking_field) == data[checking_field]

    def base_test_partial_update(self, api_client, auth_kwargs, url, test_object, data, checking_field):
        response = api_client.patch(url, data=data, **auth_kwargs)

        assert response.status_code == status.HTTP_200_OK
        test_object.refresh_from_db()
        assert getattr(test_object, checking_field) == data[checking_field]


class BaseTestDestroyView:
    def base_test_destroy(self, api_client, auth_kwargs, url):
        response = api_client.delete(url, **auth_kwargs)

        assert response.status_code == status.HTTP_204_NO_CONTENT


class BaseTestPermissionsMixin:
    def base_test_permission_denied(self, api_client, auth_kwargs, url):
        response = api_client.get(url, **auth_kwargs)

        assert response.status_code == status.HTTP_403_FORBIDDEN


class BaseTestViewSet(
    BaseTestRetrieveView, BaseTestListView, BaseTestCreateView, BaseTestUpdateView, BaseTestDestroyView
):
    pass
