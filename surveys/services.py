from surveys.models import SurveyResult


def survey_results_by_dates(survey_results):
    """
        It was decided to break all the months into segments one month before
        the exam and two after, in order to include those
        who are behind and run a little ahead

        survey_results - list of surveys.models.SurveyResult

        return:
        survey_results - list with three elements surveys.models.SurveyResult
        elements sorted by month they were created
        first - may
        second - september
        third - december
    """

    # April, MAY, June, July
    may_dates, may_results = (4, 5, 6, 7), list()
    # August, SEPTEMBER, October, November
    september_dates, september_results = (8, 9, 10, 11), list()
    # DECEMBER, January, February, March
    december_dates, december_results = (1, 2, 3, 12), list()

    for result in survey_results:
        print(result)
        print(result.created_at)
        month = result.created_at.month
        if month in december_dates:
            december_results.append(result)
        elif month in may_dates:
            may_results.append(result)
        elif month in september_dates:
            september_results.append(result)

    may_result = _get_max_or_blank_survey_result(may_results)
    september_result = _get_max_or_blank_survey_result(september_results)
    december_result = _get_max_or_blank_survey_result(december_results)
    new_results = [may_result, september_result, december_result]

    return new_results


def _get_max_or_blank_survey_result(survey_results):
    if survey_results:
        survey_result = max(survey_results, key=lambda element: element.created_at)
        return survey_result

    return _create_blank_survey_result()


def _create_blank_survey_result(result: str = "Тестирование еще не пройдено", percent: float = 0, level: int = 1):
    survey_result = SurveyResult(
        interpretation_results=result, interpretation_percent=percent, interpretation_level=level
    )
    return survey_result
