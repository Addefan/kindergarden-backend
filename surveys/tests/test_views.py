from django.test import TestCase

from children.models import Child
from core import settings
from surveys.gateways import testing_system_gateway
from surveys.models import Survey
from surveys.tasks import synchronize_surveys_task
from users.models import BaseUser


class SurveyTest(TestCase):
    def setUp(self) -> None:
        self.url = 'http://127.0.0.1:8000/api/v1'
        password = 'pbkdf2_sha256$100000$zo6HHoLMYsI1$yPEzQtxdGJQzq/XuBBv1aItPld1QTswLUWiV3rmjqfk='
        children_user = BaseUser.objects.create(
            email='surveys_test_children@gmail.com', username='surveys_test_children', first_name='123',
            last_name='456', is_email_confirmed=True, patronymic='789', role='children', password=password
        )

        self.children = Child(user=children_user)

        self.specialist = BaseUser.objects.create(
            email='surveys_test_specialist@gmail.com', username='Specialist', first_name='123', last_name='456',
            is_email_confirmed=True, patronymic='789', role='specialist', password=password
        )

        result_specialist = self.client.post(self.url + "/auth/login/", data={
            "email": 'surveys_test_specialist@gmail.com',
            "password": 'qwerty123'
        }, content_type='application/json')

        self.specialist_token = result_specialist.json()['token']

        testing_system_gateway.login()
        test = testing_system_gateway.create_test(
            name='Test surveys', interpretation_type='PhysicalDevelopmentInterpretation'
        )

        test_id = test['data']['id']
        self.test_hash = test['data']['hash']

        self.survey = Survey.objects.create(
            title='Test survey', place='portrait', url=settings.SURVEYS_HOST + f'core/run-test/{self.test_hash}',
            is_active=True,
        )

        child_id_question = testing_system_gateway.create_question(name='child_id', type_=6, test_id=test_id)
        self.child_id_question_id = child_id_question['data']['id']
        user_id_question = testing_system_gateway.create_question(name='user_id', type_=6, test_id=test_id)
        self.user_id_question_id = user_id_question['data']['id']

        question = testing_system_gateway.create_question(name='test_question', type_=0, test_id=test_id)
        self.question_id = question['data']['id']

        answer = testing_system_gateway.create_answer(self.test_hash, self.question_id, 'Вариант 1', True)
        self.answer_id = answer['data']['id']
        testing_system_gateway.create_answer(self.test_hash, self.question_id, 'Вариант 2', False)

    def run_test(self):
        session = testing_system_gateway.start_session(test_hash=self.test_hash)
        session_hash = session['data']['session_hash']
        testing_system_gateway.user_answer(self.test_hash, self.question_id, session_hash, 0, self.answer_id)
        testing_system_gateway.user_answer(self.test_hash, self.child_id_question_id, session_hash, 6, self.children.id)
        testing_system_gateway.user_answer(self.test_hash, self.user_id_question_id, session_hash, 6, self.specialist.id)

        testing_system_gateway.close_session(session_hash)

        synchronize_surveys_task()

    def test_synchronization(self):
        self.run_test()
        self.assertEqual(len(self.survey.survey_results.all()), 1)

    def test_synchronization_work_correctly(self):
        self.run_test()
        survey_result = self.survey.survey_results.first()
        self.assertEqual(survey_result.user_answers.first().user_answer, 'Вариант 1')

    # def test_synchronization_is_right(self):
    #     self.run_test()
    #     survey_result = self.survey.survey_results.first()
    #     self.assertEqual(survey_result.user_answers.first().user_answer, 'Вариант 1')
