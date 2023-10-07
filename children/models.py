from django.db import models

from children.querysets import ChildQuerySet


# Create your models here.

class Child(models.Model):
    objects = ChildQuerySet.as_manager()

    user = models.ForeignKey("users.BaseUser", on_delete=models.SET_NULL, null=True, blank=True,
                             verbose_name="Родитель")
    group = models.ForeignKey("kindergarten.Group", on_delete=models.CASCADE, null=True, blank=True,
                              verbose_name="Группа")
    first_name = models.CharField(max_length=255, verbose_name="Имя")
    last_name = models.CharField(max_length=255, verbose_name="Фамилия")
    patronymic = models.CharField(max_length=255, null=True, blank=True, verbose_name="Отчество")
    birthdate = models.DateField(null=True, blank=True, verbose_name="Дата рождения")
    birth_certificate_scan = models.FileField(upload_to='children/birth_certificate_scans', null=True, blank=True,
                                              verbose_name="Скан свидетельства о рождении")
    medcomission_scan = models.FileField(upload_to="children/medcomission_scans", null=True, blank=True,
                                         verbose_name="Скан медкомиссии")
    disability_scan = models.FileField(upload_to="children/disability_scans", null=True, blank=True,
                                       verbose_name="Скан документа об инвалидности")
    address_official = models.TextField(verbose_name="Адрес места регистрации", null=True, blank=True)
    address_real = models.TextField(verbose_name="Адрес фактического места пребывания", null=True, blank=True)
    registration_scan = models.FileField(upload_to='children/registration_scans', null=True, blank=True,
                                         verbose_name="Скан регистрации")
    pmpk = models.FileField(
        upload_to='children/pmpk', null=True, blank=True, verbose_name='Психолого-медико-педагогическая комиссия'
    )

    def save(self, **kwargs):
        return super(Child, self).save(**kwargs)

    class Meta:
        verbose_name = "Ребенок"
        verbose_name_plural = "Дети"

    def __str__(self):
        return f"{self.credentials} [{self.group if self.group else 'Без группы'}] ({self.id})"

    @property
    def credentials(self):
        return f"{self.last_name} {self.first_name} {self.patronymic if self.patronymic else ''}"


class Anamnesis(models.Model):
    text = models.TextField(verbose_name="Текст")
    child = models.OneToOneField("Child", on_delete=models.CASCADE, verbose_name="Ребенок")

    class Meta:
        verbose_name = "Анамнез"
        verbose_name_plural = "Анамнезы"

    def __str__(self):
        return f"Анамнез [{self.child.credentials}]"


class BirthCertificate(models.Model):
    child = models.OneToOneField("Child", on_delete=models.CASCADE, verbose_name="Ребенок")
    series = models.CharField(max_length=30, verbose_name="Серия")
    number = models.CharField(max_length=63, verbose_name="Номер")
    received_at = models.DateField(verbose_name="Дата получения")
    emitter = models.TextField(verbose_name="Выдан")

    class Meta:
        verbose_name = "Свидетельство о рождении"
        verbose_name_plural = "Свидетельства о рождении"

    def __str__(self):
        return f"Свидетельство о рождении [{self.child.credentials}]"


class MedicalData(models.Model):
    child = models.OneToOneField("Child", on_delete=models.CASCADE, verbose_name="Ребенок")
    health_group = models.CharField(max_length=32, verbose_name="Группа здоровья")
    medical_group_for_physical_education = models.CharField(max_length=32,
                                                            verbose_name="Медицинская группа для занятий физической культурой")
    dispansery = models.TextField(verbose_name="Сведения о диспансерном наблюдении")
    allergy = models.TextField(verbose_name="Аллергия")
    past_illnesses = models.TextField(verbose_name="Перенесенные заболевания")
    injuries_and_operations = models.TextField(verbose_name="Травмы и операции")
    vaccinations = models.TextField(verbose_name="Профилактические прививки")
    mantoux = models.TextField(verbose_name="Реакция Манту")
    recommendations = models.TextField(verbose_name="Рекомендации")

    class Meta:
        verbose_name = "Медицинские данные"
        verbose_name_plural = "Список медицинских данных"

    def __str__(self):
        return f"Медицинские данные [{self.child.credentials}]"


class Application(models.Model):
    class Statuses(models.TextChoices):
        APPROVED = 'approved', "Принят"
        DECLINED = 'declined', "Отказ"
        ON_APPROVAL = 'on_approval', "На рассмотрении"

    child = models.ForeignKey("Child", on_delete=models.CASCADE, verbose_name="Ребенок")
    is_adapted_study = models.BooleanField(
        verbose_name="Необходимо обучение по адаптированной образовательной программе")
    is_special_environ = models.BooleanField(
        verbose_name="Необходимы специальные условия для организации обучения и воспитания")
    start_study_at = models.DateField(verbose_name="Желаемая дата приема на обучение")
    status = models.CharField(max_length=15, choices=Statuses.choices, default=Statuses.ON_APPROVAL,
                              verbose_name="Статус")

    class Meta:
        verbose_name = "Заявление"
        verbose_name_plural = "Заявления"

    def __str__(self):
        return f"Заявление [{self.child.credentials}]"
