from typing import Callable

from django.db.models import QuerySet


def select_related(attribute: str) -> Callable:
    """
    Optimizes SQL queries using `select_related` QuerySet's method
    """
    def decorator(func: Callable) -> Callable:
        def wrapper(self, queryset: QuerySet) -> QuerySet:
            optimized_queryset: QuerySet = queryset.select_related(attribute)
            return func(self, optimized_queryset)
        return wrapper
    return decorator
