from django.contrib import admin
from django.db import models

from staff.models import Specialist, GovernmentAchievements, Results, Feedback


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("author", "child", "created_at", "updated_at")


@admin.register(Specialist)
class SpecialistAdmin(admin.ModelAdmin):
    class GovernmentAchievementsInline(admin.TabularInline):
        model = GovernmentAchievements
        verbose_name = "Государственная и ведомственная награда"
        verbose_name_plural = "Государственные и ведомственные награды"
        extra = 0

    class ResultsInline(admin.TabularInline):
        verbose_name = "Результативность работы"
        verbose_name_plural = "Результативность работы"
        model = Results
        extra = 0

        formfield_overrides = {
            models.TextField: {
                "widget": admin.widgets.AdminTextareaWidget(
                    attrs={"rows": 3, "cols": 40, "style": "width:400px; height:100px"}
                )
            },
        }

    fieldsets = (
        (
            None,
            {
                "fields": (
                    "user",
                    "position",
                    "date_of_birth",
                    "is_in_fam_sup_center",
                )
            },
        ),
        (
            "Основное образование",
            {
                "fields": (
                    "university_degree",
                    "university_year",
                    "university_organization",
                    "university_speciality",
                    "university_qualification",
                )
            },
        ),
        (
            "Дополнительное образование",
            {
                "fields": (
                    "additional_degree",
                    "additional_year",
                    "additional_organization",
                    "additional_speciality",
                    "additional_qualification",
                )
            },
        ),
        (
            "Профессиональная переподготовка",
            {
                "fields": (
                    "start_of_retraining",
                    "completion_of_retraining",
                    "retraining_organization",
                    "retraining_program",
                    "retraining_hours",
                )
            },
        ),
        (
            "Курсы повышения квалификации более 64 часов (за послдние 3 года)",
            {
                "fields": (
                    "qualification_gt64_date",
                    "qualification_gt64_organization",
                    "qualification_gt64_name",
                    "qualification_gt64_hours",
                )
            },
        ),
        (
            "Курсы повышения квалификации меньше 64 часов",
            {
                "fields": (
                    "qualification_lt64_date",
                    "qualification_lt64_organization",
                    "qualification_lt64_name",
                    "qualification_lt64_hours",
                )
            },
        ),
        ("Категорийный уровень", {"fields": ("category_category", "category_year", "category_proof")}),
        ("Общий стаж", {"fields": ("overall_exp_date_from", "overall_exp_years_count")}),
        ("Профильный педагогический стаж", {"fields": ("profile_exp_date_from", "profile_exp_years_count")}),
        ("Педагогический стаж (ППС) в ВУЗЕ", {"fields": ("uni_exp_date_from", "uni_exp_years_count")}),
        (
            '"Стаж в данной должности',
            {"fields": ("current_position_exp_date_from", "current_position_exp_years_count")},
        ),
        (
            "Стаж в данной организации",
            {"fields": ("current_organization_exp_date_from", "current_organization_exp_years_count")},
        ),
        ("Непрерывный стаж в КФУ", {"fields": ("kpfu_exp_date_from", "kpfu_exp_years_count")}),
        ("Научно-педагогический стаж", {"fields": ("science_exp_date_from", "science_exp_years_count")}),
        ("Выслуга лет", {"fields": ("seniority_date_from", "seniority_years_count")}),
    )

    inlines = [
        GovernmentAchievementsInline,
        ResultsInline,
    ]
