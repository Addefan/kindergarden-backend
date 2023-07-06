import React, {useState} from "react";
import {useDispatch} from "react-redux";
import {deleteQuestion, editQuestion} from "../store/questions.js";
import {Button, Card, Form} from "react-bootstrap";
import {Trash} from "react-bootstrap-icons";

const Question = ({question}) => {
  const [isEditing, setIsEditing] = useState(false);
  const [questionCopy, setQuestionCopy] = useState(question);
  const [variants, setVariants] = useState(question.variants);
  const dispatch = useDispatch()

  const deleteVariant = (id) => {
    const updatedVariants = variants.filter((variant) => variant.id !== id);
    setVariants(updatedVariants);
  }
  const saveQuestion = () => {
    const updatedQuestion = {...questionCopy, variants: variants};
    dispatch(editQuestion(updatedQuestion));
    setIsEditing(false);
  }

  const addVariant = () => {
    setVariants([...variants, {text: '', score: 0, id: Date.now()}])
  }

  const qType = questionCopy.type === '1' ? 'Выбор одного ответа' : "Множественный выбор"

  return (
    <Card className="d-flex flex-column p-sm-2 gap-2">
      <Form className='mt-2 mb-2'>
        {!isEditing && <h2>{questionCopy.text}</h2>}
        {isEditing &&
          <Form.Label className="d-flex flex-column">
            Введите вопрос
            <Form.Control as="textarea"
                          id={`question-${questionCopy.id}-text`}
                          placeholder="Вопрос"
                          required
                          value={questionCopy.text}
                          onChange={e => {
                            setQuestionCopy({...questionCopy, text: e.target.value})
                          }}
            />
          </Form.Label>}
        {variants.length !== 0 && <div>Варианты ответов:</div>}
        {variants && variants.map(variant => (
          <div className='d-flex flex-row mb-2' key={variant.id}>
            {!isEditing &&
              <>
                <Form.Control
                  as='input'
                  id={`question-${questionCopy.id}-variant-${variant.id}-text`}
                  value={variant.text}
                  className='border-radius-right-0'
                  readOnly/>
                <Form.Control
                  as='input'
                  id={`question-${questionCopy.id}-variant-${variant.id}-score`}
                  value={variant.score}
                  type='number'
                  className='border-radius-left-0 w-35'
                  readOnly/>
              </>
            }
            {isEditing &&
              <>
                <Form.Control
                  as='input'
                  id={`question-${questionCopy.id}-variant-${variant.id}-text-edit`}
                  placeholder='Вариант ответа...'
                  className='border-radius-right-0'
                  value={variant.text}
                  onChange={(e) => {
                    const updatedVariant = {...variant, text: e.target.value};
                    const updatedVariants = variants.map((v) =>
                      v.id === variant.id ? updatedVariant : v
                    );
                    setVariants(updatedVariants);
                  }}
                  required/>
                <Form.Control
                  as='input'
                  id={`question-${questionCopy.id}-variant-${variant.id}-score-edit`}
                  placeholder='Балл...'
                  type='number'
                  className='border-radius-left-0 border-radius-right-0 w-35'
                  value={variant.score}
                  onChange={(e) => {
                    const updatedVariant = {...variant, score: e.target.value};
                    const updatedVariants = variants.map((v) =>
                      v.id === variant.id ? updatedVariant : v
                    );
                    setVariants(updatedVariants);
                  }}
                  step='0.5'
                  required/>
                <Button className='border-radius-left-0' variant='outline-danger'
                        onClick={() => deleteVariant(variant.id)}>
                  <Trash/>
                </Button>
              </>}
          </div>
        ))}
        {!isEditing &&
          <>
            <div>Тип вопроса: {qType}</div>
            <div>Обязательный вопрос: {questionCopy.isRequired ? 'Да' : 'Нет'}</div>
          </>
        }
        {isEditing &&
          <>
            <Form.Label className="d-flex flex-column">
              Выберите тип вопроса
              <Form.Select
                value={questionCopy.type}
                id={`question-${questionCopy.id}-type-edit`}
                onChange={e => {
                  setQuestionCopy({...questionCopy, type: e.target.value})
                }}
                required>
                <option
                  value='1'>
                  Выбор одного ответа
                </option>
                <option
                  value='2'>
                  Множественный выбор
                </option>
              </Form.Select>
            </Form.Label>
            <Form.Check
              type="switch"
              id={`question-${questionCopy.id}-is-required-edit`}
              label="Обязательный вопрос"
              checked={questionCopy.isRequired}
              onChange={e => {
                setQuestionCopy({...questionCopy, isRequired: e.target.checked})
              }}
            />
          </>
        }
      </Form>
      {!isEditing && <Button size='sm' variant='outline-primary' onClick={() => {
        setIsEditing(true)
      }}>Редактировать вопрос</Button>}
      {isEditing &&
        <>
          <Button variant="outline-success" size='sm' onClick={addVariant}>Добавить вариант ответа</Button>
          <Button size='sm' variant='outline-primary' onClick={saveQuestion}>Сохранить вопрос</Button>
        </>
      }
      <Button className="" size="sm" variant="outline-danger" onClick={() => dispatch(deleteQuestion(question.id))}>Удалить
        вопрос</Button>
    </Card>
  )
}

export default Question