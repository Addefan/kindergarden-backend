import React from "react";
import {useDispatch} from "react-redux";
import {deleteQuestion} from "../store/questions.js";
import {Button, Card, Stack} from "react-bootstrap";

const Question = ({question}) => {
  const dispatch = useDispatch()

  const qType = question.type === 1 ? 'Выбор одного ответа' : "Множественный выбор"

  return (
      <Card className="d-flex flex-column p-sm-2">
        <h2>{question.text}</h2>
        <div>Тип вопроса: {qType}</div>
        <Button className="" size="sm" variant="outline-danger" onClick={() => dispatch(deleteQuestion(question.id))}>Удалить вопрос</Button>
      </Card>
  )
}

export default Question