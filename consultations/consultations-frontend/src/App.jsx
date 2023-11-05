import React, {useEffect, useState} from "react";
import MyButton from "./components/UI/button/MyButton";
import MyModal from "./components/UI/modal/MyModal";
import FormCreateConsultation from "./components/FormCreateConsultation";
import FormSelectSpecialist from "./components/FormSelectSpecialist";
import ConfirmConsultation from "./components/ConfirmConsultation";
import {useDispatch, useSelector} from "react-redux";
import {fetchAvailableTimes, selectAvailableTimes} from "./store/consultationSlice";
import CompletingAppointment from "./components/CompletingAppointment";

function App() {
    const [showModalForm, setShowModalForm] = useState(false);
    const [showModalSpecialist, setShowModalSpecialist] = useState(false);
    const [showModalConfirmConsultation, setShowModalConfirmConsultation] = useState(false)
    const [showFinishModal, setShowFinishModal] = useState(false)
    const consultationFullInfo = useSelector(state => state.consultationInfo.consultationInfo)
    const error = useSelector(state => state.consultationInfo.error)
    const dispatch = useDispatch()

    useEffect(() => {
        dispatch(fetchAvailableTimes())
    }, [dispatch])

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
        setShowModalForm(false)
        setShowModalSpecialist(true)
    }
    const aheadModalSpecialist = () => {
        setShowModalSpecialist(false)
        setShowModalConfirmConsultation(true)
    }

    const handleConfirmConsultation = () => {
        dispatch(selectAvailableTimes(consultationFullInfo))
        setShowModalConfirmConsultation(false)
        setShowFinishModal(true)
    }


    return (
        <div className="App">
            <div className="d-flex justify-content-center align-items-center vh-100 btn-gap">
                <MyButton className="mybtn-active btn-size"
                          onClick={() => setShowModalForm(true)}>
                    Запись на консультацию!
                </MyButton>
                <MyButton className="mybtn-active btn-size" style={{'height': '40px', 'width': '300px'}}
                          onClick={() => setShowModalForm(true)}>
                    Запись на первичную диагностику!
                </MyButton>

                <MyModal title={"Заявление на консультацию"}
                         handleClose={() => closeModalForm(setShowModalForm)}
                         size="lg"
                         show={showModalForm}>
                    <FormCreateConsultation aheadModalForm={aheadModalForm}/>
                </MyModal>
                <MyModal title={"Выбор времени записи на консультацию"}
                         handleClose={() => closeModalForm(setShowModalSpecialist)}
                         size="lg"
                         show={showModalSpecialist}>
                    {{
                        child1: <FormSelectSpecialist/>,
                        child2: <MyButton onClick={backModalSpecialist} className="mybtn-active w-25">Назад</MyButton>,
                        child3: <MyButton disabled={!(consultationFullInfo.start_time && consultationFullInfo.end_time)}
                                          onClick={aheadModalSpecialist}
                                          className={`${!(consultationFullInfo.start_time && consultationFullInfo.end_time) ? 'mybtn w-25' : 'mybtn-active w-25'}`}>Далее</MyButton>
                    }}
                </MyModal>
                <MyModal title={"Подтвердить запись на консультацию"}
                         handleClose={() => closeModalForm(setShowModalConfirmConsultation)}
                         show={showModalConfirmConsultation}>
                    {{
                        child1: <ConfirmConsultation info={consultationFullInfo}/>,
                        child2: <MyButton onClick={backModalConfirmConsultation}
                                          className="mybtn-active w-25">Назад</MyButton>,
                        child3: <MyButton onClick={handleConfirmConsultation}
                                          className="mybtn-active w-25">Подтвердить</MyButton>
                    }}
                </MyModal>
                <MyModal title={"Подтверждение"}
                         handleClose={() => closeModalForm(setShowFinishModal)}
                         show={showFinishModal}>
                    {{
                        child1: <CompletingAppointment result={error ? 'не записаны' : 'записаны'}
                                                       closeFunction={() => closeModalForm(setShowFinishModal)}/>,
                    }}
                </MyModal>
            </div>
        </div>
    );
}

export default App;
