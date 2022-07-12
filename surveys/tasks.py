from surveys.gateways import testing_system_gateway
from surveys.models import Survey, SurveyResult, UserAnswer
from core.celery import app


def create_survey_results(questions):
    session_dict = {}
    for question in questions:
        if question['name'] in ('child_id', 'user_id') and question['type']['id'] == 6:
            for user_answer in question['user_answers']:
                try:
                    session_dict[user_answer['session']['id']][question['name']] = \
                        user_answer['answer'][str(user_answer['type']['id'])]
                    session_dict[user_answer['session']['id']]['interpretation_results'] = \
                        user_answer['session']['interpretation_results']
                    session_dict[user_answer['session']['id']]['created_at'] = \
                        user_answer['session']['ended_at']
                except KeyError:
                    session_dict[user_answer['session']['id']] = {}

                    session_dict[user_answer['session']['id']][question['name']] = \
                        user_answer['answer'][str(user_answer['type']['id'])]
                    session_dict[user_answer['session']['id']]['interpretation_results'] = \
                        user_answer['session']['interpretation_results']
                    session_dict[user_answer['session']['id']]['created_at'] = \
                        user_answer['session']['ended_at']

    return session_dict


@app.task
def synchronize_surveys_task():
    surveys = Survey.objects.filter(place='portrait')
    with testing_system_gateway as testing_system:
        for survey in surveys:
            SurveyResult.objects.filter(survey=survey).delete()

            response = testing_system.test_export(survey.hash)

            session_dict = create_survey_results(response['questions'])
            new_dict = {}
            for session_id, value in session_dict.items():
                survey_result = SurveyResult.objects.create(
                    session_id=session_id,
                    survey=survey,
                    **value
                )
                new_dict[session_id] = survey_result

            for question in response['questions']:
                if question['type']['id'] != 6:
                    for user_answer in question['user_answers']:
                        UserAnswer.objects.create(
                            user_answer=user_answer,
                            is_correct=user_answer['is_correct'],
                            question=question['name'],
                            question_id=question['id'],
                            type=question['type']['description'],
                            survey_result=new_dict[user_answer['session']['id']]
                        )

    return True
