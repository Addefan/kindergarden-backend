import {useState} from "react";
import {useDispatch} from "react-redux";
import {addQuestion} from "../store/questions.js";
import {Button, Card, Container, Form} from "react-bootstrap";
import {Trash} from "react-bootstrap-icons";

const QuestionForm = ({closeEditing}) => {
  const dispatch = useDispatch();

  const [qText, setQText] = useState('');
  const [qType, setQType] = useState(1);

  const emptyVariant = {
    text: '',
    score: 0,
    id: Date.now()
  }

  const [variants, setVariants] = useState([emptyVariant])

  const addQuestionInside = (e) => {
    e.preventDefault();
    dispatch(addQuestion(qText, qType));
    setQType(1);
    setQText('');
    closeEditing();
  }

  const addVariant = () => {
    setVariants([...variants, {...emptyVariant, id: Date.now()}])
  }

  const deleteVariant = (id) => {
    setVariants([...variants.filter(variant => variant.id !== id)])
  }

  return (
    <>
      <Button variant="danger" className="m-sm-2 w-25" onClick={closeEditing}>Отменить создание</Button>
      <Container>
        <Card className="p-sm-3">
          <form className="d-flex flex-column gap-2" onSubmit={addQuestionInside}>
            <Form.Label className="d-flex flex-column">
              Введите вопрос
              <Form.Control as="textarea"
                            placeholder="Вопрос"
                            required
                            value={qText}
                            onChange={e => setQText(e.target.value)}
              />
            </Form.Label>
            <Form.Label className="d-flex flex-column">
              Выберите тип вопроса
              <Form.Select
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
            { variants.map(variant => (
              <div className='d-flex flex-row' key={variant.id}>
                <Form.Control as='input' placeholder='Вариант ответа...' className='border-radius-right-0'/>
                <Form.Control as='input' placeholder='Балл...'
                              className='border-radius-left-0 border-radius-right-0 w-35'/>
                <Button className='border-radius-left-0' variant='outline-danger' onClick={() => deleteVariant(variant.id)}>
                  <Trash/>
                </Button>
              </div>
            ))}
            <Button variant="outline-success" size='sm' onClick={addVariant}>Добавить вариант ответа</Button>
            <Button variant="primary" size="sm" type="submit">Добавить вопрос</Button>
          </form>
        </Card>
      </Container>
    </>
  )
}

export default QuestionForm