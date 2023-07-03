from django.db.models import QuerySet
from django.db.models.functions import Concat


class SessionQuerySet(QuerySet):
    def add_credentials(self):
        """
        adds new field `credentials` = child.last_name + child.first_name + child.patronymic
        """
        return self.annotate(credentials=Concat("child__last_name", "child__first_name",
                                                "child__patronymic"))
