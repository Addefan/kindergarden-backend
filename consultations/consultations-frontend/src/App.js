import MyButton from "./components/UI/button/MyButton";
import MyModal from "./components/UI/modal/MyModal";
import {useState} from "react";
import FormCreateConsultation from "./components/FormCreateConsultation";
import FormSelectSpecialist from "./components/FormSelectSpecialist";

function App() {
    const [showModalForm, setModalForm] = useState(false);
    const [showModalTime, setModalTime] = useState(false);

    const closeModalForm = (setCloseFunction) => {
        setCloseFunction(false)
    }

    const confirmModalForm = () => {
        // confirmData() TODO
        setModalForm(false)
        setModalTime(true)
    }
    const confirmModalTime = () => {
        // confirmData() TODO
        setModalTime(false)
    }

    return (
        <div className="App">
            <div className="d-flex justify-content-center align-items-center vh-100">
                <MyButton className="center-block mybtn-active" onClick={() => setModalForm(true)}>
                    Запись на консультацию
                </MyButton>
                <MyModal title={"Заявление на консультацию"}
                         handleClose={() => closeModalForm(setModalForm)}
                         show={showModalForm}>
                    <FormCreateConsultation handleConfirm={confirmModalForm}/>
                </MyModal>
                <MyModal title={"Выбор времени записи на консультацию"}
                         handleClose={() => closeModalForm(setModalTime)}
                         show={showModalTime}>
                    <FormSelectSpecialist handleConfirm={confirmModalTime}/>
                </MyModal>
            </div>
        </div>
    );
}

export default App;
