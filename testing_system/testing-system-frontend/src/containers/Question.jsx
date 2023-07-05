import React from "react";
import {useDispatch} from "react-redux";
import {deleteQuestion} from "../store/questions.js";
import {Button, Card, Form} from "react-bootstrap";

const Question = ({question}) => {
  const dispatch = useDispatch()

  const qType = question.type === 1 ? 'Выбор одного ответа' : "Множественный выбор"

  return (
    <Card className="d-flex flex-column p-sm-2">
      <h2>{question.text}</h2>
      <div>Тип вопроса: {qType}</div>
      <Form className='mt-2 mb-2'>
        {question.variants && question.variants.map(variant => (
          <div className='d-flex flex-row mb-2' key={variant.id}>
            <Form.Control as='input' value={variant.text} className='border-radius-right-0' readOnly/>
            <Form.Control as='input' value={variant.score} type='number' className='border-radius-left-0 w-35' readOnly/>
          </div>
        ))}
      </Form>
      <Button className="" size="sm" variant="outline-danger" onClick={() => dispatch(deleteQuestion(question.id))}>Удалить
        вопрос</Button>
    </Card>
  )
}

export default Question