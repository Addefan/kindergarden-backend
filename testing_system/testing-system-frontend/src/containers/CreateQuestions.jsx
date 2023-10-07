import React, {useEffect, useState} from "react";
import {useDispatch, useSelector} from "react-redux"
import "../index.css"
import Question from "./Question.jsx";
import {editQuestion, loadQuestions, selectIsLoading, selectResults, setResults} from "../store/questions.js";
import {Button, Card, Container} from "react-bootstrap";
import QuestionForm from "./QuestionForm.jsx";


function CreateQuestions() {
  const dispatch = useDispatch();
  const questions = useSelector(selectResults);
  const isLoading = useSelector(selectIsLoading);
  const [isEditingQuestion, setIsEditingQuestion] = useState(false);
  const [lastDraggableQuestion, setLastDraggableQuestion] = useState(null);


  useEffect(() => {
    dispatch(loadQuestions());
  }, [])

  const startEditing = () => {
    setIsEditingQuestion(true)
  }

  const closeEditing = () => {
    setIsEditingQuestion(false)
  }

  function dragStartHandler(e, question) {
    setLastDraggableQuestion(question);
  }

  function dragEndHandler(e) {
  }

  function dragOverHandler(e) {
    e.preventDefault()
  }

  function dragDropHandler(e, question) {
    e.preventDefault()
    dispatch(setResults(questions.map(q => {
      if (q.id === question.id) {
        const newQuestion = {...q, order: lastDraggableQuestion.order}
        dispatch(editQuestion(newQuestion))
        return newQuestion
      } else if (q.id === lastDraggableQuestion.id) {
        const newQuestion = {...q, order: question.order}
        dispatch(editQuestion(newQuestion))
        return newQuestion
      }
      return q
    })));
  }

  const sortQuestions = (a, b) => {
    if (a.order > b.order)
      return 1
    else
      return -1
  }

  const getQuestionOrder = () => {
    let order = 0
    questions.forEach(question => {
      if (question.order && question.order > order)
        order = question.order;
    })
    return order + 1
  }

  return (

    <Container className="d-flex flex-column align-items-center mb-5 mt-5">
      <h1 className="p-sm-3">Вопросы</h1>
      {isLoading && <h3>Загрузка...</h3>}
      {questions.length === 0 && <h3>Здесь пока что нет вопросов</h3>}
      {questions.length !== 0 &&
        <div className="d-flex flex-column p-sm-2 gap-2 w-100">
          {questions.slice().sort(sortQuestions).map((question, index) => (
            <Card
              className="d-flex flex-column p-sm-3 gap-2"
              key={question.id}
              draggable
              onDragStart={(e) => dragStartHandler(e, question)}
              onDragLeave={(e) => dragEndHandler(e)}
              onDragEnd={(e) => dragEndHandler(e)}
              onDragOver={(e) => dragOverHandler(e)}
              onDrop={(e) => dragDropHandler(e, question)}
            >
              <Question
                question={question}
                idx={index}
              />
            </Card>
          ))}
        </div>
      }
      {isEditingQuestion && <QuestionForm
        closeEditing={closeEditing}
        questionOrder={getQuestionOrder()}
      ></QuestionForm>}
      {!isEditingQuestion &&
        <Button variant="success" className="m-sm-2 w-25" onClick={startEditing}>Добавить вопрос</Button>}
    </Container>)
}

export default CreateQuestions
