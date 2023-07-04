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


@register.filter(name="call_function")
def call_function(obj, function_name: str):
    """
    Calls function without parameters inside django templates html code

    Example: {{ queryset_objects|call_function:"all" }}
    """
    return get_attr(obj, function_name)()
