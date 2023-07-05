import {useState} from "react";
import {useDispatch} from "react-redux";
import {addQuestion} from "../store/questions.js";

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
      <button onClick={closeEditing}>Отменить создание</button>
      <form className="question-form" onSubmit={addQuestionInside}>
        <label className="question-label">
          Введите вопрос
          <textarea
            placeholder="Вопрос"
            required
            value={qText}
            onChange={e => setQText(e.target.value)}
          />
        </label>
        <label className="question-label">
          Выберите тип вопроса
          <select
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
          </select>
        </label>
        <button type="submit">Добавить вопрос</button>
      </form>
    </>
  )
}

export default QuestionForm