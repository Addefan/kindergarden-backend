import React, {useEffect, useState} from "react";
import {useDispatch, useSelector} from "react-redux"
import QuestionForm from "./QuestionForm.jsx";
import "../index.css"
import Question from "./Question.jsx";
import {loadQuestions, selectIsLoading, selectResults} from "../store/questions.js";


function App() {
  const dispatch = useDispatch();
  const questions = useSelector(selectResults)
  const isLoading = useSelector(selectIsLoading)
  const [isEditingQuestion, setIsEditingQuestion] = useState(false);

  useEffect(() => {
    dispatch(loadQuestions());
  }, [])

  const startEditing = () => {setIsEditingQuestion(true)}

  const closeEditing = () => {setIsEditingQuestion(false)}

  return (<div className="questions">
    <div className="title">Вопросы:</div>
    {isLoading && <p>Загрузка...</p>}
    {questions.length === 0 && <p>Здесь пока что нет вопросов</p>}
    {questions.map((question) => (
      <Question question={question} key={question.id}/>))}
    {isEditingQuestion && <QuestionForm
      closeEditing={closeEditing}
    ></QuestionForm>}
    {!isEditingQuestion && <button onClick={startEditing}>Добавить вопрос</button>}
  </div>)
}

export default App
