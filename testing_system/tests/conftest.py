import pytest

from testing_system.tests.factories import (
    TestFactory,
    SessionFactory,
    QuestionFactory,
    VariantFactory,
    AnswerFactory,
    InterpretationRangesFactory,
)


@pytest.fixture
def test(user_for_specialist_creation):
    return TestFactory(author=user_for_specialist_creation)


@pytest.fixture
def test_with_questions(test):
    question = QuestionFactory(test=test)
    VariantFactory(question=question)

    return test


@pytest.fixture
def session(test, child):
    return SessionFactory(test=test, child=child)


@pytest.fixture
def session_with_answer(test_with_questions):
    session = SessionFactory(test=test_with_questions)
    for question in test_with_questions.questions.all():
        AnswerFactory(test=test_with_questions, session=session, variants=question.variants.all())

    return session


@pytest.fixture
def question(test):
    return QuestionFactory(test=test)


@pytest.fixture
def interpretation_range(test):
    return InterpretationRangesFactory(test=test)


@pytest.fixture
def test_with_auth_user(client, test):
    client.force_login(test.author)
    return test


@pytest.fixture
def session_with_auth_user(client, session):
    client.force_login(session.test.author)
    return session
