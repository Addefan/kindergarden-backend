import {Fragment, useState} from "react";
import {useDispatch} from "react-redux";
import {addQuestion} from "../store/questions.js";
import {Button, Card, Container, Form} from "react-bootstrap";
import {Trash} from "react-bootstrap-icons";

const QuestionForm = ({closeEditing}) => {
  const dispatch = useDispatch();

  const [qText, setQText] = useState('');
  const [qType, setQType] = useState(1);
  const [isRequired, setIsRequired] = useState(false);

  const emptyVariant = {
    text: '',
    score: '',
    adaptive_text: ''
  }

  const [qVariants, setQVariants] = useState([{...emptyVariant, id: Date.now()}])

  const addQuestionInside = (e) => {
    e.preventDefault();
    dispatch(addQuestion(qText, qType, qVariants, isRequired));
    setQType(1);
    setQText('');
    closeEditing();
  }

  const addVariant = () => {
    setQVariants([...qVariants, {...emptyVariant, id: Date.now()}])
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
            <Form.Label className="d-flex flex-column">
              Введите вопрос
              <Form.Control as="textarea"
                            id="question-text"
                            placeholder="Вопрос"
                            required
                            value={qText}
                            onChange={e => setQText(e.target.value)}
              />
            </Form.Label>
            <div>Варианты ответа:</div>
            {qVariants.map((variant, index) => (
              <Fragment key={variant.id}>
                {qVariants.length > 1 && index !== 0 && <>
                  <hr/>
                </>}
                <div className='d-flex flex-row'>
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
                  <Form.Control
                    as='input'
                    id={`score-${variant.id}`}
                    placeholder='Балл...'
                    type='number'
                    className='border-radius-left-0 border-radius-right-0 w-35'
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
                  <Button className='border-radius-left-0' variant='outline-danger'
                          onClick={() => deleteVariant(variant.id)}>
                    <Trash/>
                  </Button>
                </div>
                <Form.Control
                  as='textarea'
                  id={`adaptive-text-${variant.id}`}
                  placeholder='Текст для адаптивной образовательной программы'
                  value={variant.adaptive_text}
                  onChange={(e) => {
                    const updatedVariant = {...variant, adaptive_text: e.target.value};
                    const updatedVariants = qVariants.map((v) =>
                      v.id === variant.id ? updatedVariant : v
                    );
                    setQVariants(updatedVariants)
                  }}
                  required/>
              </Fragment>
            ))}
            <Form.Label className="d-flex flex-column">
              Выберите тип вопроса
              <Form.Select
                id='question-type'
                onChange={e => setQType(e.target.value)}
                required>
                <option
                  value={1}
                  defaultValue>
                  Выбор одного ответа
                </option>
                <option
                  value={2}>
                  Множественный выбор
                </option>
              </Form.Select>
            </Form.Label>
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
            <Button variant="primary" size="sm" type="submit">Добавить вопрос</Button>
          </Form>
        </Card>
      </Container>
    </>
  )
}

export default QuestionForm