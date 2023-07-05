import React from "react";
import {useDispatch} from "react-redux";
import {deleteQuestion} from "../store/questions.js";

const Question = ({question}) => {
  const dispatch = useDispatch()

  const qType = question.type === 1 ? 'Выбор одного ответа' : "Множественный выбор"

  return (
    <div className="question">
      <div>{question.text}</div>
      <div>Тип вопроса: {qType}</div>
      <button onClick={() => dispatch(deleteQuestion(question.id))}>Удалить вопрос</button>
    </div>
  )
}

export default Question