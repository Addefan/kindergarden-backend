from django.db import models

from staff.choices import CategoryChoices


class Specialist(models.Model):
    user = models.OneToOneField("users.BaseUser", on_delete=models.CASCADE, verbose_name='Пользователь')
    position = models.CharField(max_length=255, verbose_name='Должность')
    date_of_birth = models.DateField(verbose_name='Дата рождения', null=True, blank=True)
    university_degree = models.CharField(max_length=64, verbose_name='Уровень образования', null=True, blank=True)
    university_year = models.IntegerField(null=True, blank=True, verbose_name='Год')
    university_organization = models.TextField(null=True, blank=True,
                                               verbose_name='Наименование образовательной организации')
    university_speciality = models.TextField(null=True, blank=True, verbose_name='Специальность')
    university_qualification = models.TextField(null=True, blank=True, verbose_name='Квалификация')
    additional_degree = models.CharField(max_length=64, null=True, blank=True, verbose_name='Уровень образования')
    additional_year = models.IntegerField(null=True, blank=True, verbose_name='Год')
    additional_organization = models.TextField(null=True, blank=True,
                                               verbose_name='Наименование образовательной организации')
    additional_speciality = models.TextField(null=True, blank=True, verbose_name='Специальность')
    additional_qualification = models.TextField(null=True, blank=True, verbose_name='Квалификация')
    start_of_retraining = models.DateField(null=True, blank=True, verbose_name="Дата начала проф. переподготовки")
    completion_of_retraining = models.DateField(null=True, blank=True, verbose_name="Дата окончания проф. переподготовки")
    retraining_organization = models.TextField(null=True, blank=True,
                                               verbose_name='Наименование образовательной организации')
    retraining_program = models.TextField(null=True, blank=True, verbose_name='Программа переподготовки')
    retraining_hours = models.IntegerField(null=True, blank=True, verbose_name='Количество часов')
    qualification_gt64_date = models.DateField(null=True, blank=True, verbose_name='Дата выдачи документа о  КПК')
    qualification_gt64_organization = models.TextField(null=True, blank=True,
                                                       verbose_name='Наименование образовательной организации')
    qualification_gt64_name = models.TextField(null=True, blank=True, verbose_name='Название КПК')
    qualification_gt64_hours = models.IntegerField(null=True, blank=True, verbose_name='Количество часов')
    qualification_lt64_date = models.DateField(null=True, blank=True, verbose_name='Дата выдачи документа о  КПК')
    qualification_lt64_organization = models.TextField(null=True, blank=True,
                                                       verbose_name='Наименование образовательной организации')
    qualification_lt64_name = models.TextField(null=True, blank=True, verbose_name='Название КПК')
    qualification_lt64_hours = models.IntegerField(null=True, blank=True, verbose_name='Количество часов')
    category_category = models.CharField(max_length=64, null=True, blank=True,
                                         verbose_name='кв.категори/ СЗД/ без категории')
    category_year = models.IntegerField(null=True, blank=True, verbose_name='Год присвоения')
    category_proof = models.TextField(null=True, blank=True, verbose_name='Подтверждающий документ')

    overall_exp_date_from = models.DateField(null=True, blank=True, verbose_name='С какого года')
    overall_exp_years_count = models.IntegerField(null=True, blank=True, verbose_name='Количество лет')
    profile_exp_date_from = models.DateField(null=True, blank=True, verbose_name='С какого года')
    profile_exp_years_count = models.IntegerField(null=True, blank=True, verbose_name='Количество лет')
    uni_exp_date_from = models.DateField(null=True, blank=True, verbose_name='С какого года')
    uni_exp_years_count = models.IntegerField(null=True, blank=True, verbose_name='Количество лет')
    current_position_exp_date_from = models.DateField(null=True, blank=True, verbose_name='С какого года')
    current_position_exp_years_count = models.IntegerField(null=True, blank=True, verbose_name='Количество лет')
    current_organization_exp_date_from = models.DateField(null=True, blank=True, verbose_name='С какого года')
    current_organization_exp_years_count = models.IntegerField(null=True, blank=True, verbose_name='Количество лет')
    kpfu_exp_date_from = models.DateField(null=True, blank=True, verbose_name='С какого года')
    kpfu_exp_years_count = models.IntegerField(null=True, blank=True, verbose_name='Количество лет')
    science_exp_date_from = models.DateField(null=True, blank=True, verbose_name='С какого года')
    science_exp_years_count = models.IntegerField(null=True, blank=True, verbose_name='Количество лет')
    seniority_date_from = models.DateField(null=True, blank=True, verbose_name='С какого года')
    seniority_years_count = models.IntegerField(null=True, blank=True, verbose_name='Количество лет')
    kpfu_employee_page_url = models.URLField(null=True, blank=True, verbose_name="Ссылка на профиль")
    is_in_fam_sup_center = models.BooleanField(null=True, blank=True, default=True,
                                               verbose_name="Сотрудник центра сопр. семьи")

    class Meta:
        verbose_name = 'Специалист'
        verbose_name_plural = "Специалисты"

    def __str__(self):
        return f"{self.credentials} [{self.position}]"

    @property
    def credentials(self):
        user = self.user
        return f"{user.last_name} {user.first_name} {user.patronymic if user.patronymic is not None else ''}"


class GovernmentAchievements(models.Model):
    specialist = models.ForeignKey('Specialist', on_delete=models.CASCADE, verbose_name='Специалист')
    key = models.TextField(verbose_name="Тип")
    value = models.TextField(verbose_name="Информация")


class PedagogicalCertification(models.Model):
    specialist = models.ForeignKey("Specialist", on_delete=models.CASCADE, verbose_name="Специалист",
                                   related_name="pedagogical_certifications")
    year = models.IntegerField(verbose_name="Год прохождения")
    category = models.CharField(max_length=25, choices=CategoryChoices.choices, verbose_name="Категория")


class Results(models.Model):
    specialist = models.ForeignKey('Specialist', on_delete=models.CASCADE, verbose_name='Специалист')
    type = models.TextField(verbose_name="Тип")
    type_info = models.TextField(null=True, blank=True, verbose_name="Информация")
    level = models.CharField(max_length=255, null=True, blank=True, verbose_name='Уровень')
    year = models.IntegerField(verbose_name='Год')


class Feedback(models.Model):
    child = models.ForeignKey('children.Child', on_delete=models.CASCADE)
    text = models.TextField(null=False, blank=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    author = models.ForeignKey('staff.Specialist', on_delete=models.CASCADE)
    is_internal = models.BooleanField()

    class Meta:
        verbose_name = 'Комментарий к детям'
        verbose_name_plural = 'Комментарии к детям'


class Event(models.Model):
    title = models.CharField(max_length=255, verbose_name="Название")
    description = models.TextField(verbose_name="Описание")
    started_at = models.DateTimeField(verbose_name="Дата и время начала")
    ended_at = models.DateTimeField(verbose_name="Дата и время окончания")
    specialist = models.ForeignKey("Specialist", on_delete=models.CASCADE,
                                   verbose_name="Специалист", related_name='events')

    class Meta:
        verbose_name = "Мероприятие"
        verbose_name_plural = "Мероприятия"
