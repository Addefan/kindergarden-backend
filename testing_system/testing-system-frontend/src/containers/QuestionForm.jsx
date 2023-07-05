import {Fragment, useState} from "react";
import {useDispatch} from "react-redux";
import {addQuestion} from "../store/questions.js";
import {Button, Card, Col, Container, Form, FormLabel, FormSelect, FormText, Row} from "react-bootstrap";

const QuestionForm = ({closeEditing}) => {

  const dispatch = useDispatch();
  const [qText, setQText] = useState('');
  const [qType, setQType] = useState(1);

  const addQuestionInside = (e) => {
    e.preventDefault();
    dispatch(addQuestion(qText, qType));
    setQType(1);
    setQText('');
    closeEditing();
  }

  return (
    <>
      <Button variant="danger" className="m-sm-2 w-25" onClick={closeEditing}>Отменить создание</Button>
      <Container>
        <Card className="p-sm-2">
          <form className="d-flex flex-column" onSubmit={addQuestionInside}>
                <Form.Label className="d-flex flex-column mb-3">
                  Введите вопрос
                  <Form.Control as="textarea"
                    placeholder="Вопрос"
                    required
                    value={qText}
                    onChange={e => setQText(e.target.value)}
                  />
                </Form.Label>
            <Form.Label className="d-flex flex-column mb-3">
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
            <Button variant="primary" size="sm" type="submit">Добавить вопрос</Button>
          </form>
        </Card>
      </Container>
    </>
  )
}

export default QuestionForm