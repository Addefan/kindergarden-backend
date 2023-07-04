import React, {useEffect, useState} from "react";
import { useDispatch, useSelector } from "react-redux"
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

  function addForm(e) {
    setIsEditingQuestion(true);
  }


  // const deleteQuestion = (id) => {
  //   fetch(`http://localhost:8000/questions/${id}`, {method: "DELETE"})
  //     .then(r => {
  //       const newQuestions = questions.filter(question => question.id !== id)
  //       setQuestions(newQuestions);
  //     })
  // }

  const addQuestion = (text, type) => {
    const question = {
      text: text, type: type
    }
    fetch('http://localhost:8000/questions', {
      method: "POST", headers: {
        "Content-Type": "application/json",
      }, body: JSON.stringify(question)
    }).then(r => {
      // fetchData()
    })
  }

  const deleteQuestion = () => {};

  const closeEditing = () => {
    setIsEditingQuestion(false);
  }

  return (<div className="questions">
    <div className="title">Вопросы:</div>
    {isLoading && <p>Загрузка...</p>}
    {questions.length === 0 && <p>Здесь пока что нет вопросов</p>}
    {questions.map((question) => (
      <Question question={question} deleteQuestion={deleteQuestion} key={question.id}/>))}
    {isEditingQuestion && <QuestionForm
      addQuestion={addQuestion}
      closeEditing={closeEditing}
    ></QuestionForm>}
    {!isEditingQuestion && <button onClick={addForm}>Добавить вопрос</button>}
  </div>)
}

export default App
