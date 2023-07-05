from typing import Iterable

from django import template

register = template.Library()


@register.filter(name="getattr")
def get_attr(obj, attr_name):
    """
    Try to get an attribute from an object.

    Example: {% if block|getattr:"editable" %}
    """
    return getattr(obj, attr_name, "")


@register.filter(name="get")
def get(obj: dict, attr_name: str):
    """
    Try to get a value from a dictionary.

    Example: {% if block|get:"editable" %}
    """
    try:
        return obj.get(attr_name)
    except AttributeError:
        return None
