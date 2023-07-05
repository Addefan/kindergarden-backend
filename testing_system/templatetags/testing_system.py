from urllib.parse import urlencode
from pathlib import Path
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


@register.inclusion_tag(Path("testing_system") / "tags" / "query_params_link.html")
def query_params_link(query_params: dict, **kwargs):
    """
    Merges GET request parameters,
    doesn't provide for case of using multiple values for one query parameter(a=1&a=2&a=3...)
    Example:
        query_params_link({"a": 1, "b": 7, "c": 8}, d=5, b=11) = "?a=1&b=11&c=8&d=5"
    """
    query_params = {key: value[0] for key, value in query_params.items()}
    query_params |= kwargs
    get_parameters: str = f"?{urlencode(query_params)}"
    return {"query_params": get_parameters}



