from django.db import IntegrityError
from django.db.models import Max

from surveys.gateways import testing_system_gateway
from surveys.models import Survey, SurveyResult, UserAnswer
from core.celery import app


def get_sessions(questions):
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
                session_dict[user_answer['session']['id']]['interpretation_level'] = \
                    int(user_answer['session']['interpretation_level'])
                session_dict[user_answer['session']['id']]['interpretation_percent'] = \
                    user_answer['session']['interpretation_percent']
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

            session_dict = get_sessions(response['questions'])
            if session_dict:
                session_survey_result_dict = {}
                for session_id, value in session_dict.items():
                    try:
                        survey_result = SurveyResult.objects.create(
                            session_id=session_id,
                            survey=survey,
                            **value
                        )
                        session_survey_result_dict[session_id] = survey_result
                    except IntegrityError:
                        pass

                user_answers_list = []
                for question in response['questions']:
                    if question['name'] in ('child_id', 'user_id'):
                        continue
                    for user_answer in question['user_answers']:
                        question_type_id = question['type']['id']
                        answers = user_answer['answer'][str(question_type_id)]
                        if not isinstance(answers, list):
                            answers = [answers]
                        for answer_id in answers:
                            for answer in list(filter(lambda el: el['id'] == answer_id, user_answer['answers'])):
                                try:
                                    user_answers_list.append(UserAnswer(
                                        user_answer=', '.join(answer['value'] for answer in user_answer['answers']),
                                        is_correct=user_answer['is_correct'],
                                        question=question['name'],
                                        question_id=question['id'],
                                        type=question['type']['description'],
                                        point_value=answer['point_value'],
                                        survey_result=session_survey_result_dict[user_answer['session']['id']]
                                    ))
                                except KeyError:
                                    pass
                UserAnswer.objects.bulk_create(user_answers_list, ignore_conflicts=True)
    return True
