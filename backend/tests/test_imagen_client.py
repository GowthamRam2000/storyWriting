"""Unit tests for the image client."""

from inspect import signature

from app.services.imagen_client import ImagenClient


def test_default_aspect_ratio_is_supported() -> None:
    default = signature(ImagenClient.generate_image).parameters["aspect_ratio"].default

    assert default in {"1:1", "9:16", "16:9", "4:3", "3:4"}
