import React, {Fragment, useState} from "react";
import {useDispatch} from "react-redux";
import {deleteQuestion, editQuestion} from "../store/questions.js";
import {Button, Card, FloatingLabel, Form, Table} from "react-bootstrap";
import {Trash} from "react-bootstrap-icons";

const Question = ({question, idx}) => {
  const [isEditing, setIsEditing] = useState(false);
  const [questionCopy, setQuestionCopy] = useState(question);
  const [variants, setVariants] = useState([...question.variants]);
  const [lastDraggableVariant, setLastDraggableVariant] = useState(null);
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

  const getOrder = () => {
    let order = 0
    variants.forEach(variant => {
      if (variant.order && variant.order > order)
        order = variant.order;
    })
    return order + 1
  }

  const addVariant = () => {
    setVariants([...variants, {text: '', score: 0, ind_edu_program_text: '', interpretation_text: '', order: getOrder(), id: Date.now()}])
  }

  const qType = questionCopy.type === 'select' ? 'Выбор одного ответа' : "Множественный выбор"

  function dragStartHandler(e, variant) {
    setLastDraggableVariant(variant);
  }

  function dragEndHandler(e) {
  }

  function dragOverHandler(e) {
    e.preventDefault()
  }

  function dragDropHandler(e, variant) {
    e.preventDefault()
    setVariants(variants.map(v => {
      if (v.id === variant.id) {
        return {...v, order: lastDraggableVariant.order}
      } else if (v.id === lastDraggableVariant.id) {
        return {...v, order: variant.order}
      }
      return v
    }));
  }

  const sortVariants = (a, b) => {
    if (a.order > b.order)
      return 1
    else
      return -1
  }

  return (
    <>
      <Form className='p-sm-3 d-flex flex-column gap-2'>
        {!isEditing &&
          <>
            <h2>{idx + 1}. {questionCopy.name}</h2>
            <Table hover responsive>
              <thead>
              <tr>
                <th>№</th>
                <th>Вариант ответа</th>
                <th>Текст для индивидуальной образовательной программы</th>
                <th>Текст для заключения</th>
                <th className='w-10'>Балл</th>
              </tr>
              </thead>
              <tbody>
              {variants && variants.sort(sortVariants).map((variant, index) => (
                <tr key={variant.id}

                >
                  <td>{index + 1}</td>
                  <td>{variant.text}</td>
                  <td>{variant.ind_edu_program_text}</td>
                  <td>{variant.interpretation_text}</td>
                  <td>{variant.score}</td>
                </tr>
              ))}
              </tbody>
            </Table>
            <div>Тип вопроса: {qType}</div>
            <div>Обязательный вопрос: {questionCopy.is_required ? 'Да' : 'Нет'}</div>
          </>
        }
        {isEditing &&
          <>
            <FloatingLabel label="Вопрос" className="d-flex flex-column form-floating-text">
              <Form.Control as="textarea"
                            id={`question-${questionCopy.id}-name`}
                            placeholder="Вопрос"
                            required
                            value={questionCopy.name}
                            onChange={e => {
                              setQuestionCopy({...questionCopy, name: e.target.value})
                            }}
              />
            </FloatingLabel>
            {variants.length !== 0 && <div>Варианты ответа:</div>}
            {variants && variants.sort(sortVariants).map((variant) => (
              <Fragment key={variant.id}>
                <Card
                  draggable
                  className='cursor-grab p-sm-2 gap-2'
                  onDragStart={(e) => dragStartHandler(e, variant)}
                  onDragLeave={(e) => dragEndHandler(e)}
                  onDragEnd={(e) => dragEndHandler(e)}
                  onDragOver={(e) => dragOverHandler(e)}
                  onDrop={(e) => dragDropHandler(e, variant)}
                >
                  <div className='d-flex flex-row'>
                    <FloatingLabel label="Вариант ответа" className="flex-fill form-floating-text">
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
                    </FloatingLabel>
                    <FloatingLabel label="Балл" className="form-floating-text">
                    <Form.Control
                      as='input'
                      id={`question-${questionCopy.id}-variant-${variant.id}-score-edit`}
                      placeholder='Балл...'
                      type='number'
                      className='border-radius-left-0 border-radius-right-0'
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
                    </FloatingLabel>
                    <Button className='border-radius-left-0' variant='outline-danger'
                            onClick={() => deleteVariant(variant.id)}>
                      <Trash/>
                    </Button>
                  </div>
                  <FloatingLabel label="Текст для индивидуальной образовательной программы"
                                 className="flex-fill form-floating-text">
                  <Form.Control
                    as='textarea'
                    id={`question-${questionCopy.id}-variant-${variant.id}-adaptive-text-edit`}
                    placeholder='Текст для индивидуальной образовательной программы'
                    value={variant.ind_edu_program_text}
                    onChange={(e) => {
                      const updatedVariant = {...variant, ind_edu_program_text: e.target.value};
                      const updatedVariants = variants.map((v) =>
                        v.id === variant.id ? updatedVariant : v
                      );
                      setVariants(updatedVariants)
                    }}
                    required/>
                  </FloatingLabel>
                  <FloatingLabel label="Текст для заключения"
                                 className="flex-fill form-floating-text">
                  <Form.Control
                    as='textarea'
                    id={`question-${questionCopy.id}-variant-${variant.id}-interpretation-text-edit`}
                    placeholder='Текст для заключения'
                    value={variant.interpretation_text}
                    onChange={(e) => {
                      const updatedVariant = {...variant, interpretation_text: e.target.value};
                      const updatedVariants = variants.map((v) =>
                        v.id === variant.id ? updatedVariant : v
                      );
                      setVariants(updatedVariants)
                    }}
                    />
                  </FloatingLabel>
                </Card>
              </Fragment>
            ))}
            <FloatingLabel label="Выберите тип вопроса" className="d-flex flex-column form-floating-text">
              <Form.Select
                value={questionCopy.type}
                id={`question-${questionCopy.id}-type-edit`}
                onChange={e => {
                  setQuestionCopy({...questionCopy, type: e.target.value})
                }}
                required>
                <option
                  value='select'>
                  Выбор одного ответа
                </option>
                <option
                  value='multiselect'>
                  Множественный выбор
                </option>
              </Form.Select>
            </FloatingLabel>
            <Form.Check
              type="switch"
              id={`question-${questionCopy.id}-is-required-edit`}
              label="Обязательный вопрос"
              checked={questionCopy.is_required}
              onChange={e => {
                setQuestionCopy({...questionCopy, is_required: e.target.checked})
              }}
            />
          </>
        }
      </Form>
      {
        isEditing &&
        <>
          <Button variant="outline-success" size='sm' onClick={addVariant}>Добавить вариант ответа</Button>
          <Button size='sm' variant='outline-primary' onClick={saveQuestion}>Сохранить вопрос</Button>
        </>
      }
      {
        !isEditing &&
        <>
          <Button size='sm' variant='outline-primary' onClick={() => {
            setIsEditing(true)
          }}>Редактировать вопрос</Button>
        </>
      }
      <Button className="" size="sm" variant="outline-danger" onClick={() => dispatch(deleteQuestion(question.id))}>Удалить
        вопрос</Button>
    </>
  )
}

export default Question