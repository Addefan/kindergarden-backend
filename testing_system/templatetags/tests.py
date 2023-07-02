from django import template

register = template.Library()


@register.filter(name="getattr")
def get_attr(obj, attr_name):
    """Try to get an attribute from an object.

    Example: {% if block|getattr:"editable" %}
    """
    return getattr(obj, attr_name, "")
