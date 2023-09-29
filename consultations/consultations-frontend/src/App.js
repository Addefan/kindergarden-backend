import MyButton from "./components/UI/button/MyButton";
import MyModal from "./components/UI/modal/MyModal";
import {useState} from "react";
import FormCreateConsultation from "./components/FormCreateConsultation";

function App() {
    const [showModalForm, setModalForm] = useState(false);
    const [showModalTime, setModalTime] = useState(false);

    const closeModalForm = () => {
        setModalForm(false)
    }

    const confirmModalForm = () => {
        // confirmData() TODO
        setModalForm(false)
        setModalTime(true)
    }
    // const confirmModalTime = () => {
    //     // confirmData() TODO
    //     setModalTime(false)
    // }

    return (
        <div className="App">
            <div className="d-flex justify-content-center align-items-center vh-100">
                <MyButton className="center-block" onClick={() => setModalForm(true)}>
                    Запись на консультацию
                </MyButton>
                <MyModal title={"Заявление на консультацию"}
                         handleClose={closeModalForm}
                         show={showModalForm}>
                    <FormCreateConsultation handleConfirm={confirmModalForm}/>
                </MyModal>
                <MyModal title={"Выбор времени записи на консультацию"}
                         handleClose={closeModalForm}
                         show={showModalTime}>
                </MyModal>
            </div>
        </div>
    );
}

export default App;
