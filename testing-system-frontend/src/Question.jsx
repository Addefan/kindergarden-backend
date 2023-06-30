import React from "react";

const Question = ({question, deleteQuestion}) => {

  const qType = question.type === 1 ? 'Выбор одного ответа' : "Множественный выбор"

  return (
    <div className="question">
      <div>{question.text}</div>
      <div>Тип вопроса: {qType}</div>
      <button onClick={() => deleteQuestion(question.id)}>Удалить вопрос</button>
    </div>
  )
}

export default Question