from django.db import IntegrityError
from django.db.models import Max

from surveys.gateways import testing_system_gateway
from surveys.models import Survey, SurveyResult, UserAnswer
from core.celery import app


def create_survey_results(questions):
    session_dict = {}
    for question in questions:
        if question['name'] in ('child_id', 'user_id') and question['type']['id'] == 6:
            for user_answer in question['user_answers']:
                if not session_dict.get(user_answer['session']['id']):
                    session_dict[user_answer['session']['id']] = {}

                session_dict[user_answer['session']['id']][question['name']] = \
                    user_answer['answer'][str(user_answer['type']['id'])]
                session_dict[user_answer['session']['id']]['interpretation_results'] = \
                    user_answer['session']['interpretation_results']
                session_dict[user_answer['session']['id']]['created_at'] = \
                    user_answer['session']['started_at']

    return session_dict


@app.task
def synchronize_surveys_task():
    surveys = Survey.objects.filter(place='portrait').prefetch_related('survey_results')
    with testing_system_gateway as testing_system:
        for survey in surveys:
            session_started_at__max = survey.survey_results.all().aggregate(Max('created_at'))['created_at__max']

            if session_started_at__max:
                session_started_at__max = session_started_at__max.strftime("%Y-%m-%dT%H:%M:%S.%fZ")

            response = testing_system.test_export(
                survey.hash,
                session_start=session_started_at__max
            )

            if not response:
                continue

            session_dict = create_survey_results(response['questions'])
            if session_dict:
                new_dict = {}
                for session_id, value in session_dict.items():
                    try:
                        survey_result = SurveyResult.objects.create(
                            session_id=session_id,
                            survey=survey,
                            **value
                        )
                        new_dict[session_id] = survey_result
                    except IntegrityError:
                        pass

                for question in response['questions']:
                    if question['name'] not in ('child_id', 'user_id'):
                        user_answers_list = []
                        for user_answer in question['user_answers']:
                            try:
                                user_answers_list.append(UserAnswer(
                                    user_answer=', '.join(answer['value'] for answer in user_answer['answers']),
                                    is_correct=user_answer['is_correct'],
                                    question=question['name'],
                                    question_id=question['id'],
                                    type=question['type']['description'],
                                    survey_result=new_dict[user_answer['session']['id']]
                                ))
                            except KeyError:
                                pass
                        UserAnswer.objects.bulk_create(user_answers_list)

    return True

def synchronize_surveys_task_testing():
    print("started")
    surveys = Survey.objects.filter(place='portrait').prefetch_related('survey_results')
    with testing_system_gateway as testing_system:
        print("surveys")
        print(surveys)
        for survey in surveys:
            session_started_at__max = survey.survey_results.all().aggregate(Max('created_at'))['created_at__max']
            print("session_started_at__max")
            print(session_started_at__max)

            if session_started_at__max:
                session_started_at__max = session_started_at__max.strftime("%Y-%m-%dT%H:%M:%S.%fZ")

            response = testing_system.test_export(
                survey.hash,
                session_start=session_started_at__max
            )
            print("response")
            print(response)

            if not response:
                continue

            session_dict = create_survey_results(response['questions'])
            if session_dict:
                new_dict = {}
                for session_id, value in session_dict.items():
                    try:
                        survey_result = SurveyResult.objects.create(
                            session_id=session_id,
                            survey=survey,
                            **value
                        )
                        new_dict[session_id] = survey_result
                    except IntegrityError:
                        pass
                print("new_dict")
                print(new_dict)
                return

                for question in response['questions']:
                    if question['name'] not in ('child_id', 'user_id'):
                        user_answers_list = []
                        for user_answer in question['user_answers']:
                            try:
                                user_answers_list.append(UserAnswer(
                                    user_answer=', '.join(answer['value'] for answer in user_answer['answers']),
                                    is_correct=user_answer['is_correct'],
                                    question=question['name'],
                                    question_id=question['id'],
                                    type=question['type']['description'],
                                    survey_result=new_dict[user_answer['session']['id']]
                                ))
                            except KeyError:
                                pass
                        UserAnswer.objects.bulk_create(user_answers_list)

    return True
