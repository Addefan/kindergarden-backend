import React, {useEffect, useState} from "react";
import {useDispatch, useSelector} from "react-redux"
import QuestionForm from "./QuestionForm.jsx";
import "../index.css"
import Question from "./Question.jsx";
import {loadQuestions, selectIsLoading, selectResults} from "../store/questions.js";
import {Button, Container} from "react-bootstrap";


function CreateQuestions() {
  const dispatch = useDispatch();
  const questions = useSelector(selectResults)
  const isLoading = useSelector(selectIsLoading)
  const [isEditingQuestion, setIsEditingQuestion] = useState(false);

  useEffect(() => {
    dispatch(loadQuestions());
  }, [])

  const startEditing = () => {
    setIsEditingQuestion(true)
  }

  const closeEditing = () => {
    setIsEditingQuestion(false)
  }

  return (

    <Container className="d-flex flex-column align-items-center mb-5 mt-5">
      <h1 className="p-sm-3">Вопросы</h1>
      {isLoading && <h3>Загрузка...</h3>}
      {questions.length === 0 && <h3>Здесь пока что нет вопросов</h3>}
      <Container className="d-flex flex-column p-sm-2 gap-2">
        {questions.map((question) => (
          <Question question={question} key={question.id}/>))}
      </Container>
      {isEditingQuestion && <QuestionForm
        closeEditing={closeEditing}
      ></QuestionForm>}
      {!isEditingQuestion &&
        <Button variant="success" className="m-sm-2 w-25" onClick={startEditing}>Добавить вопрос</Button>}
    </Container>)
}

export default CreateQuestions
