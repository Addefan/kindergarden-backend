COLUMN_HEADER_SPECIALIST_TIMETABLE = {
    "titles": [
        "Дата",
        "Время",
        "Название",
        "ФИО или группа",
        "Образовательная область",
        "Название организованной образовательной деятельности (ООД)",
        "Тема организованной образовательной деятельности (ООД)",
        "Цель организованной образовательной деятельности (ООД)",
        "Используемая литература (автор, название, № ООД, страница)",
    ],
    "column_width": [15, 22, 30, 30, 38, 38, 38, 38, 38],
    "height": 72,
    "style": {
        "alignment": {
            "horizontal": "center",
            "vertical": "center",
            "wrapText": True,
            "shrink_to_fit": True,
        },
        "font": {
            "name": "Arial",
            "size": 14,
            "bold": True,
            "color": "FF000000",
        },
    },
}

BODY_SPECIALIST_TIMETABLE = {
    "style": {
        "alignment": {
            "horizontal": "center",
            "vertical": "center",
            "wrapText": True,
            "shrink_to_fit": True,
        },
        "font": {
            "name": "Arial",
            "size": 14,
            "bold": False,
            "color": "FF000000",
        },
    },
    "height": 40,
}


def change_column_header(fields):
    titles = []
    all_fields = {
        "title": "Название",
        "time": "Время",
        "date": "Дата",
        "group_or_child": "ФИО или группа",
        "educational_area": [
            "Образовательная область",
            "Название организованной образовательной деятельности (ООД)",
            "Тема организованной образовательной деятельности (ООД)",
            "Цель организованной образовательной деятельности (ООД)",
            "Используемая литература (автор, название, № ООД, страница)",
        ],
    }
    for field in fields:
        if field == "educational_area":
            titles.extend(all_fields[field])
        else:
            titles.append(all_fields[field])
    COLUMN_HEADER_SPECIALIST_TIMETABLE["titles"] = titles
