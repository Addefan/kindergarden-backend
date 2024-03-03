from enum import Enum, IntEnum

from django.db import models


class QuestionType(models.TextChoices):
    SELECT = "select", "Select"
    MULTISELECT = "multiselect", "Multiselect"


class Months(IntEnum):
    JANUARY = 1
    FEBRUARY = 2
    MARCH = 3
    APRIL = 4
    MAY = 5
    JUNE = 6
    JULY = 7
    AUGUST = 8
    SEPTEMBER = 9
    OCTOBER = 10
    NOVEMBER = 11
    DECEMBER = 12


class AgeRanges(Enum):
    FROM_1_TO_3_YEARS_OLD = "1-3 года"
    FROM_3_TO_4_YEARS_OLD = "3-4 года"
    FROM_4_TO_5_YEARS_OLD = "4-5 лет"
    FROM_5_TO_6_YEARS_OLD = "5-6 лет"
    FROM_6_TO_7_YEARS_OLD = "6-7 лет"


class Headers(Enum):
    FULL_NAME = "ФИО ребенка"
    STARTED_AT = "Дата прохождения"
    TEST_NAME = "Название тестирования"
    SCORE_COUNT = "Количество полученных баллов"
    INTERPRETATION_TEXT = "Текст заключения"
    IND_EDU_PROGRAM_TEXT = "Текст адаптивной образовательной программы"
    QUESTION = "Вопрос"
    ANSWER = "Ответ"


class YandexFormResultStatus(models.TextChoices):
    queued = "queued", "Ожидает рассмотрения"
    declined = "declined", "Отклонено"
    accepted = "accepted", "Принято"


class YandexFormResultAnswerFields(Enum):
    credentials = "Фамилия Имя Отчество"
    name = "Название Вашей конкурсной работы"
    nomination = "Номинация"
    competition_work = "Конкурсная работа"
    annotations = "Аннотации"
    status = "Статус заявления"


class NominationChoices(models.TextChoices):
    ASD_diagnostics = (
        1,
        "Методическое пособие по применению технологий в организации ранней помощи детям с РАС и другими ментальными нарушениями",
    )
    ASD_preschool_education = (
        2,
        "Методическое пособие по обучению детей с РАС и другими ментальными нарушениями в дошкольных организациях",
    )
    ASD_junior_education = (
        3,
        "Методическое пособие по обучению детей с РАС и другими ментальными нарушениями в начальном общем образовании",
    )
    ASD_accompaniment = (
        4,
        "Методическое пособие по сопровождению семей, воспитывающих детей с РАС и другими ментальными нарушениями",
    )
    socially_significant_events = 5, "Методические разработки социально значимых мероприятий"
    teacher_and_parent_interaction = (
        6,
        "Наглядно-информационные материалы для организации взаимодействия педагога и родителя(законного представителя) в образовательных организациях",
    )
