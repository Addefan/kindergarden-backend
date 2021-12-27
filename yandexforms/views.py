import codecs
import json

from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt

from yandexforms.models import Form, Answer


@csrf_exempt
def log_request(request):
    string = request.body.decode('utf-8')
    string = codecs.decode(string, 'unicode_escape')
    string = string.replace('\n', '\\u0000')
    rpc = json.loads(string)
    answers = rpc['params']['answers']
    title = rpc['params']['title']
    form_id = rpc['params']['form_id']
    answers = answers.split('\0\0')
    answers = [i.split('\0') for i in answers]
    form = Form.objects.create(form_id=form_id, title=title)
    for question, answer in answers:
        Answer.objects.create(form=form, question=question, answer=answer)
    return HttpResponse('ok', status=200,)
