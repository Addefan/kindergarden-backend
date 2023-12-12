import {Fragment, useState} from "react";
import {useDispatch} from "react-redux";
import {addQuestion} from "../store/questions.js";
import {Button, Card, Container, FloatingLabel, Form} from "react-bootstrap";
import {Trash} from "react-bootstrap-icons";

const QuestionForm = ({closeEditing, questionOrder}) => {
  const dispatch = useDispatch();

  const [qText, setQText] = useState('');
  const [qType, setQType] = useState('select');
  const [lastDraggableVariant, setLastDraggableVariant] = useState(null);
  const [isRequired, setIsRequired] = useState(false);


  const emptyVariant = {
    text: '',
    score: '',
    ind_edu_program_text: '',
    interpretation_text: '',
    order: 0
  }

  const [qVariants, setQVariants] = useState([{...emptyVariant, id: Date.now()}])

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
    setQVariants(qVariants.map(v => {
      if (v.id === variant.id) {
        return {...v, order: lastDraggableVariant.order}
      } else if (v.id === lastDraggableVariant.id) {
        return {...v, order: variant.order}
      }
      return v
    }));
  }

  const addQuestionInside = (e) => {
    e.preventDefault();
    dispatch(addQuestion(qText, qType, qVariants, isRequired, questionOrder));
    setQType('select');
    setQText('');
    closeEditing();
  }

  const sortVariants = (a, b) => {
    if (a.order > b.order)
      return 1
    else
      return -1
  }

  const getOrder = () => {
    let order = 0
    qVariants.forEach(variant => {
      if (variant.order && variant.order > order)
        order = variant.order;
    })
    return order + 1
  }

  const addVariant = () => {
    setQVariants([...qVariants, {...emptyVariant, id: Date.now(), order: getOrder()}])
  }

  const deleteVariant = (id) => {
    console.log(qVariants)
    setQVariants([...qVariants.filter(variant => variant.id !== id)])
  }

  return (
    <>
      <Button variant="danger" className="m-sm-2 w-25 " onClick={closeEditing}>Отменить создание</Button>
      <Container>
        <Card className="p-sm-3">
          <Form className="d-flex flex-column gap-2" onSubmit={addQuestionInside}>
            <FloatingLabel label="Введите вопрос" className="d-flex flex-column form-floating-text">
              <Form.Control as="textarea"
                            id="question-text"
                            placeholder="Вопрос"
                            required
                            value={qText}
                            onChange={e => setQText(e.target.value)}
              />
            </FloatingLabel>
            <div>Варианты ответа:</div>
            {qVariants.sort(sortVariants).map(variant => (
              <Fragment key={variant.id}>
                <Card
                  draggable
                  className='cursor-grab p-sm-2 gap-2'
                  onDragStart={(e) => dragStartHandler(e, variant)}
                  onDragLeave={(e) => dragEndHandler(e)}
                  onDragEnd={(e) => dragEndHandler(e)}
                  onDragOver={(e) => dragOverHandler(e)}
                  onDrop={(e) => dragDropHandler(e, variant)}>
                  <div className='d-flex flex-row'>
                    <FloatingLabel label="Вариант ответа" className="flex-fill form-floating-text">
                    <Form.Control
                      as='input'
                      id={`text-${variant.id}`}
                      placeholder='Вариант ответа...'
                      className='border-radius-right-0'
                      value={variant.text}
                      onChange={(e) => {
                        const updatedVariant = {...variant, text: e.target.value};
                        const updatedVariants = qVariants.map((v) =>
                          v.id === variant.id ? updatedVariant : v
                        );
                        setQVariants(updatedVariants)
                      }}
                      required/>
                    </FloatingLabel>
                    <FloatingLabel label="Балл" className="form-floating-text">
                    <Form.Control
                      as='input'
                      id={`score-${variant.id}`}
                      placeholder='Балл...'
                      type='number'
                      className='border-radius-left-0 border-radius-right-0'
                      value={variant.score}
                      onChange={(e) => {
                        const updatedVariant = {...variant, score: e.target.value};
                        const updatedVariants = qVariants.map((v) =>
                          v.id === variant.id ? updatedVariant : v
                        );
                        setQVariants(updatedVariants)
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
                    id={`ind-edu-program-text-${variant.id}`}
                    placeholder='Текст для индивидуальной образовательной программы'
                    value={variant.ind_edu_program_text}
                    onChange={(e) => {
                      const updatedVariant = {...variant, ind_edu_program_text: e.target.value};
                      const updatedVariants = qVariants.map((v) =>
                        v.id === variant.id ? updatedVariant : v
                      );
                      setQVariants(updatedVariants)
                    }}
                    />
                  </FloatingLabel>
                  <FloatingLabel label="Текст для заключения"
                                 className="flex-fill form-floating-text">
                  <Form.Control
                    as='textarea'
                    id={`interpretation-text-${variant.id}`}
                    placeholder='Текст для заключения'
                    value={variant.interpretation_text}
                    onChange={(e) => {
                      const updatedVariant = {...variant, interpretation_text: e.target.value};
                      const updatedVariants = qVariants.map((v) =>
                        v.id === variant.id ? updatedVariant : v
                      );
                      setQVariants(updatedVariants)
                    }}
                    />
                  </FloatingLabel>

                </Card>
              </Fragment>
            ))}
            <FloatingLabel label="Выберите тип вопроса" className="d-flex flex-column">
              <Form.Select
                id='question-type'
                onChange={e => setQType(e.target.value)}
                required>
                <option
                  value='select'
                  defaultValue>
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
              id="is-required-question"
              label="Обязательный вопрос"
              checked={isRequired}
              onChange={e => {
                setIsRequired(e.target.checked)
              }}
            />
            <Button variant="outline-success" size='sm' onClick={addVariant}>Добавить вариант ответа</Button>
            <Button variant="primary" size="sm" type="submit">Сохранить вопрос</Button>
          </Form>
        </Card>
      </Container>
    </>
  )
}

export default QuestionForm