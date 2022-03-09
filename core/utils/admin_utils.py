from django.urls import reverse


def get_model_change(model_instance):
    info = (model_instance._meta.app_label, model_instance._meta.model_name)
    admin_url = reverse('admin:%s_%s_change' % info, args=(model_instance.id,))
    return admin_url


def get_model_changelist(model):
    info = (model._meta.app_label, model._meta.model_name)
    admin_url = reverse('admin:%s_%s_changelist' % info)
    return admin_url
