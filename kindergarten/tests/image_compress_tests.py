from django.shortcuts import reverse
from rest_framework import status


def test_non_valid_image_compress(api_client, auth_kwargs):
    response = api_client.post(reverse("image_compress"), data={"url": "https://unreal"})

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_image_compress(api_client, auth_kwargs):
    response = api_client.post(
        reverse("image_compress"),
        data={
            "url": "https://storage.googleapis.com/gweb-uniblog-publish-prod/images/"
            "logo_Google_FullColor_3x_830x27.max-600x600.format-webp.webp"
        },
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.get("Content-Disposition") == 'attachment; filename="image.jpeg"'
