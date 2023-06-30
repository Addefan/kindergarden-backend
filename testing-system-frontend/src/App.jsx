import React, {useEffect, useState} from "react";
import QuestionForm from "./QuestionForm.jsx";
import "./index.css"
import Question from "./Question.jsx";
import questionForm from "./QuestionForm.jsx";

function App() {
  const [isEditingQuestion, setIsEditingQuestion] = useState(false);
  const [questions, setQuestions] = useState(null)

  function addForm(e) {
    setIsEditingQuestion(true);
  }

  const fetchData = () => {
    fetch("http://localhost:8000/questions", {
      method: "GET"
    })
      .then(res => res.json())
      .then(data => {
        setQuestions(data);
        console.log('questions updated')
      })
  }

  useEffect(() => {
    fetchData();
  }, [])

  const deleteQuestion = (id) => {
    fetch(`http://localhost:8000/questions/${id}`, {method: "DELETE"})
      .then(r => {
        const newQuestions = questions.filter(question => question.id !== id)
        setQuestions(newQuestions);
      })
  }

  const addQuestion = (text, type) => {

    const question = {
      text: text,
      type: type
    }
    fetch('http://localhost:8000/questions', {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(question)
    }).then(r => {
      fetchData()
    })
  }

  const closeEditing = () => {
    setIsEditingQuestion(false);
  }

  return (
    <div className="questions">
      <div className="title">Вопросы:</div>
      {!questions || questions.length === 0 && <p>Здесь пока что нет вопросов</p>}
      {questions && questions.map((question) => (
        <Question question={question} deleteQuestion={deleteQuestion} key={question.id}/>
      ))}
      {isEditingQuestion && <QuestionForm
        addQuestion={addQuestion}
        closeEditing={closeEditing}
      ></QuestionForm>}
      {!isEditingQuestion && <button onClick={addForm}>Добавить вопрос</button>}
    </div>
  )
}

export default App
