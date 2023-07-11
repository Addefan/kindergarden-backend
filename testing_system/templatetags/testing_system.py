from urllib.parse import urlencode
from pathlib import Path

from django import template
from django.conf import settings
from django.http import HttpRequest

from testing_system.services.breadcrumbs import BaseBreadcrumbsFactory, AbstractBreadcrumbsFactory, Breadcrumb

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


@register.filter(name="split")
def split(obj: str, separator: str):
    return obj.split(separator)


@register.filter(name="zip")
def zip_arrays(list1: list, list2: list):
    return zip(list1, list2)


@register.inclusion_tag(Path("testing_system") / "tags" / "query_params_link.html")
def query_params_link(query_params: dict, **kwargs):
    """
    Merges GET request parameters,
    doesn't provide for case of using multiple values for one query parameter(a=1&a=2&a=3...)
    Example:
        query_params_link({"a": 1, "b": 7, "c": 8}, d=5, b=11) = "?a=1&b=11&c=8&d=5"
    If you need to remove some get parameters from request,
     you should assign them empty string value.
     Example:
         query_params = {"a": 1, "b": 7, "c": "r"}, kwargs = {"d": 6, "a": 4, "c": ""} =>
         => query_params_link(query_params, kwargs) = "?a=4&b=7&d=6"
    """
    query_params = {key: value[0] for key, value in query_params.items()}
    query_params |= kwargs
    query_params = {key: value for key, value in query_params.items() if value != ""}
    get_parameters: str = f"?{urlencode(query_params)}"
    return {"query_params": get_parameters}


@register.inclusion_tag(Path("testing_system") / "tags" / "breadcrumbs.html", takes_context=True)
def breadcrumbs(context) -> dict[str, list[Breadcrumb]]:
    url_path: str = context['request'].path

    breadcrumbs_factory: AbstractBreadcrumbsFactory = BaseBreadcrumbsFactory(context, url_path)
    breadcrumbs_list: list[Breadcrumb] = breadcrumbs_factory.generate_breadcrumbs()

    return {"breadcrumbs": breadcrumbs_list,
            "current_url": url_path if url_path[-1] != "/" else url_path[:-1]}
