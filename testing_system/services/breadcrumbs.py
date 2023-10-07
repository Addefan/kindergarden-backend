import re
from abc import ABC, abstractmethod
from re import Pattern
from typing import Optional

from django.db.models.options import Options

# don't remove this import
from testing_system.models import *

"""
<url_part>: <translation>,
"""
BREADCRUMBS_TRANSLATION: dict[str, str] = {
    "create": "Создать",
    "import": "Импортировать",
    "results": "Результаты",
    "start": "Начать",
    "external": "Возраст",
    "subject_areas": "Области",
    "external_child": "Внешний пользователь",
    "select_group": "Выбор группы",
    "select_child": "Выбор ребенка",
}

BREADCRUMBS_EXCLUDED: dict[Pattern, set[str]] = {
    re.compile(r"^/testing_system/tests/\d+/questions/create$"): {"questions"}
}

BREADCRUMBS_EXCEPTIONS: list[str] = []

"""
<url_part>: [<model_name>, <field or fields chain>, <model instance getter field>]
"""
BREADCRUMBS_DYNAMIC_URLS_RULES: dict[str, list] = {
    "tests": ["test", "name", "id"],
    "sessions": ["session", "child.credentials", "id"],
}


class Breadcrumb:
    def __init__(self, url: str, label: str):
        self.url = url
        self.label = label

    def __str__(self):
        return self.label


class AbstractBreadcrumbsFactory(ABC):
    """
    BreadcrumbFactory creates `Breadcrumb` class instances.
    Derived classes should implement `generate_breadcrumbs()` method.
    """
    def __init__(self, context, path: str):
        self._context = context
        self.path = path

    @property
    def context(self):
        return self._context

    @abstractmethod
    def generate_breadcrumbs(self):
        pass


class BaseBreadcrumbsFactory(AbstractBreadcrumbsFactory):
    """
    Implementation of `AbstractBreadcrumbsFactory` abstract class.
    """
    root = "testing_system"
    translator = BREADCRUMBS_TRANSLATION
    dynamic_urls_rules = BREADCRUMBS_DYNAMIC_URLS_RULES
    exceptions = BREADCRUMBS_EXCEPTIONS
    excluded = BREADCRUMBS_EXCLUDED
    breadcrumb_max_size = 40

    def create_dynamic_url_label(self, url_parts: list[str], url_part: str, index: int) -> str:
        """
        The main idea to create dynamic url part label is to check previous one (it must be a static url).
        Example:
            `/tests/<slug: string>/` => `<slug: string>` - dynamic url part, `tests` - static url part.

        Dynamic breadcrumbs generation algorithm consists of 2 cases:
        1)If dynamic url part (e.g <int:id>) is the last one, its value will be used to get model instance.
           Model (model_name) and its required field (label) are defined using `dynamic_urls_rules` variable.
           Example:
               url_path = `/tests/3/` => `3` is dynamic url part, and it's the last one,
                so breadcrumb = context.get('test').name (required field - `name`)
        2)Otherwise, the breadcrumb will be obtained by querying the database for an instance
          of the class corresponding to the previous url part.
          Example:
              url_path = `tests/3/sessions` => `3` is dynamic url part, but it isn't the last one,
               so breadcrumb = Test.objects.get(id=`3`).name (required_field - `name`, getter field - `id`)
        """
        model_name, labels, getter_attribute = self.dynamic_urls_rules[url_parts[index - 1]]
        if index == len(url_parts) - 1:
            instance = self.context.get(model_name)
        else:
            model = globals().get(model_name.capitalize())
            instance = model.objects.get(**{getter_attribute: url_part})
        for label in labels.split("."):
            instance = getattr(instance, label, label)
        breadcrumb = instance[0].capitalize() + instance[1:]

        return breadcrumb

    @staticmethod
    def get_model_meta_options(url_part: str) -> Optional[Options]:
        """
        Gets model options (class `Meta` content) using string corresponding to the class name.
        Example:
            get_model_meta_options('tests') = <Options for Test>
        """
        return getattr(globals().get(url_part[:-1].capitalize()), "_meta", None)

    def generate_breadcrumbs(self) -> list[Breadcrumb]:
        """
        These rules must be followed by application URL patterns to use this method:
            1)Each static part of the url must match the application model
               or be added to the settings variable `BREADCRUMBS_TRANSLATION`
            2)It's forbidden to use 2 dynamic url parts in a row. (`/abc/2/1/...` - no way!)
        """
        url_parts: list[str] = self.path.split("/")
        breadcrumbs: list[Breadcrumb] = []
        curr_url: str = ""
        excluded_set: set[str] = set()
        
        for re_path in self.excluded:
            if re.match(re_path, self.path):
                excluded_set = self.excluded[re_path]

        for i, url_part in enumerate(url_parts):
            if url_part == "":
                continue

            curr_url += f"/{url_part}"
            if url_part == self.root:
                continue
            options = self.get_model_meta_options(url_part)
            breadcrumb = self.translator.get(url_part) or getattr(options, "verbose_name_plural", None)

            if breadcrumb is None:
                breadcrumb = self.create_dynamic_url_label(url_parts, url_part, i)
            elif url_part not in self.exceptions:
                previous_options = self.get_model_meta_options(url_parts[i - 1])
                model_verbose_name = getattr(previous_options, "verbose_name", "").lower()
                breadcrumb = f"{breadcrumb} {model_verbose_name}"
            breadcrumb = min(breadcrumb, breadcrumb[:self.breadcrumb_max_size] + "...", key=len)

            if url_part not in excluded_set:
                breadcrumbs.append(Breadcrumb(url=curr_url, label=breadcrumb))

        return breadcrumbs

