import MyButton from "./components/UI/button/MyButton";
import MyModal from "./components/UI/modal/MyModal";
import React, {useState} from "react";
import FormCreateConsultation from "./components/FormCreateConsultation";
import FormSelectSpecialist from "./components/FormSelectSpecialist";
import ConfirmConsultation from "./components/ConfirmConsultation";

function App() {
    const [showModalForm, setShowModalForm] = useState(false);
    const [showModalSpecialist, setShowModalSpecialist] = useState(false);
    const [showModalConfirmConsultation, setShowModalConfirmConsultation] = useState(false)

    const closeModalForm = (setCloseFunction) => {
        setCloseFunction(false)
    }
    const backModalSpecialist = () => {
        setShowModalSpecialist(false)
        setShowModalForm(true)
    }
    const backModalConfirmConsultation = () => {
        setShowModalConfirmConsultation(false)
        setShowModalSpecialist(true)
    }
    const aheadModalForm = () => {
        // confirmData() TODO
        setShowModalForm(false)
        setShowModalSpecialist(true)
    }
    const aheadModalSpecialist = () => {
        // confirmData() TODO
        setShowModalSpecialist(false)
        setShowModalConfirmConsultation(true)
    }

    const handleConfirmConsultation = () => {
        // confirmData() TODO
        setShowModalConfirmConsultation(false)
    }


    return (
        <div className="App">
            <div className="d-flex justify-content-center align-items-center vh-100">
                <MyButton className="center-block mybtn-active" onClick={() => setShowModalForm(true)}>
                    Запись на консультацию
                </MyButton>
                <MyModal title={"Заявление на консультацию"}
                         handleClose={() => closeModalForm(setShowModalForm)}
                         show={showModalForm}>
                    <FormCreateConsultation aheadModalForm={aheadModalForm}/>
                </MyModal>
                <MyModal title={"Выбор времени записи на консультацию"}
                         handleClose={() => closeModalForm(setShowModalSpecialist)}
                         show={showModalSpecialist}>
                    {{
                        child1 :<FormSelectSpecialist aheadModalSpecialist={aheadModalSpecialist}/>,
                        child2: <MyButton onClick={backModalSpecialist} className="mybtn-active">Назад</MyButton>
                    }}
                </MyModal>
                <MyModal title={"Подтвердить запись на консультацию"}
                         handleClose={() => closeModalForm(setShowModalConfirmConsultation)}
                         show={showModalConfirmConsultation}>
                    {{
                        child1: <ConfirmConsultation/>,
                        child2: <MyButton onClick={backModalConfirmConsultation} className="mybtn-active">Назад</MyButton>,
                        child3: <MyButton onClick={handleConfirmConsultation} className="mybtn-active">Подтвердить</MyButton>
                    }}
                </MyModal>
            </div>
        </div>
    );
}

export default App;
