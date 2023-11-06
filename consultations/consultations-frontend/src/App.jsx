import React, {useEffect, useState} from "react";
import MyButton from "./components/UI/button/MyButton";
import MyModal from "./components/UI/modal/MyModal";
import FormUserInfo from "./components/FormUserInfo/FormUserInfo.jsx";
import FormSelectSpecialist from "./components/FormSelectSpecialist";
import ConfirmConsultation from "./components/ConfirmConsultation";
import {useDispatch, useSelector} from "react-redux";
import {fetchAvailableTimes, selectAvailableTimes} from "./store/consultationSlice";
import {primaryDiagnosticSignUp} from "./store/primaryDiagnosticSlice.js";
import CompletingAppointment from "./components/CompletingAppointment";
import {modalCloseOpen} from "./utils/modalCloseOpen.js";
import {addConsultationInfo} from "./store/consultationSlice.js"
import {addPrimaryDiagnosticInfo} from "./store/primaryDiagnosticSlice.js";


function App() {
    const [showModalFormConsultation, setShowModalFormConsultation] = useState(false);
    const [showModalFormPrimaryDiagnostic, setShowModalFormPrimaryDiagnostic] = useState(false);
    const [showModalSpecialist, setShowModalSpecialist] = useState(false);
    const [showModalConfirmConsultation, setShowModalConfirmConsultation] = useState(false)
    const [showFinishModalConsultation, setShowFinishModalConsultation] = useState(false)
    const [showFinishModalPrimaryDiagnostic, setShowFinishModalPrimaryDiagnostic] = useState(false)

    const consultationFullInfo = useSelector(state => state.consultationInfo.consultationInfo)
    const consultationIsLoading = useSelector(state => state.consultationInfo.loading)
    const primaryDiagnosticFullInfo = useSelector(state => state.primaryDiagnosticInfo.primaryDiagnosticInfo)
    const consultationError = useSelector(state => state.consultationInfo.error)
    const primaryDiagnosticError = useSelector(state => state.primaryDiagnosticInfo.error)
    const dispatch = useDispatch()

    useEffect(() => {
        dispatch(fetchAvailableTimes())
    }, [dispatch])

    const closeModalForm = (setCloseFunction) => {
        setCloseFunction(false)
    }

    const handleFinish = (apiEndpoint, userInfo, needClose, needOpen) => {
        dispatch(apiEndpoint(userInfo))
        modalCloseOpen(needClose, needOpen)
    }


    return (
        <div className="App">
            <div className="d-flex justify-content-center align-items-center vh-100 btn-gap">
                <MyButton className="mybtn-active btn-size"
                          onClick={() => setShowModalFormConsultation(true)}>
                    Запись на консультацию!
                </MyButton>
                <MyButton className="mybtn-active btn-size" style={{'height': '40px', 'width': '300px'}}
                          onClick={() => setShowModalFormPrimaryDiagnostic(true)}>
                    Запись на первичную диагностику!
                </MyButton>

                <MyModal title={"Заявление на консультацию"}
                         handleClose={() => closeModalForm(setShowModalFormConsultation)}
                         size="lg"
                         show={showModalFormConsultation}>
                    {{
                        child1: <FormUserInfo
                            userInfo={consultationFullInfo}
                            addHandler={addConsultationInfo}
                            isLoading={consultationIsLoading}
                            submitModalForm={() => modalCloseOpen(setShowModalFormConsultation, setShowModalSpecialist)}
                        />

                    }}
                </MyModal>
                <MyModal title={"Заявление на первичную диагностику"}
                         handleClose={() => closeModalForm(setShowModalFormPrimaryDiagnostic)}
                         size="lg"
                         show={showModalFormPrimaryDiagnostic}>
                    {{
                        child1: <FormUserInfo
                            userInfo={primaryDiagnosticFullInfo}
                            addHandler={addPrimaryDiagnosticInfo}
                            submitModalForm={() => handleFinish(primaryDiagnosticSignUp, primaryDiagnosticFullInfo, setShowModalFormPrimaryDiagnostic, setShowFinishModalPrimaryDiagnostic)}
                        />

                    }}
                </MyModal>
                <MyModal title={"Выбор времени записи на консультацию"}
                         handleClose={() => closeModalForm(setShowModalSpecialist)}
                         size="lg"
                         show={showModalSpecialist}>
                    {{
                        child1: <FormSelectSpecialist/>,
                        child2: <MyButton
                            onClick={() => modalCloseOpen(setShowModalSpecialist, setShowModalFormConsultation)}
                            className="mybtn-active w-25">Назад</MyButton>,
                        child3: <MyButton disabled={!(consultationFullInfo.start_time && consultationFullInfo.end_time)}
                                          onClick={() => modalCloseOpen(setShowModalSpecialist, setShowModalConfirmConsultation)}
                                          className={`${!(consultationFullInfo.start_time && consultationFullInfo.end_time) ? 'mybtn w-25' : 'mybtn-active w-25'}`}>Далее</MyButton>
                    }}
                </MyModal>
                <MyModal title={"Подтвердить запись на консультацию"}
                         handleClose={() => closeModalForm(setShowModalConfirmConsultation)}
                         show={showModalConfirmConsultation}>
                    {{
                        child1: <ConfirmConsultation info={consultationFullInfo}/>,
                        child2: <MyButton
                            onClick={() => modalCloseOpen(setShowModalConfirmConsultation, setShowModalSpecialist)}
                            className="mybtn-active w-25">Назад</MyButton>,
                        child3: <MyButton onClick={() => handleFinish(selectAvailableTimes,consultationFullInfo, setShowModalConfirmConsultation, setShowFinishModalConsultation)}
                                          className="mybtn-active w-25">Подтвердить</MyButton>
                    }}
                </MyModal>
                <MyModal title={"Подтверждение"}
                         handleClose={() => closeModalForm(setShowFinishModalConsultation)}
                         show={showFinishModalConsultation}>
                    {{
                        child1: <CompletingAppointment error={consultationError} forType='на консультацию'
                                                       closeFunction={() => closeModalForm(setShowFinishModalConsultation)}/>,
                    }}
                </MyModal>
                <MyModal title={"Подтверждение"}
                         handleClose={() => closeModalForm(setShowFinishModalPrimaryDiagnostic)}
                         show={showFinishModalPrimaryDiagnostic}>
                    {{
                        child1: <CompletingAppointment error={primaryDiagnosticError} forType='на первичную диагностику'
                                                       closeFunction={() => closeModalForm(setShowFinishModalPrimaryDiagnostic)}/>,
                    }}
                </MyModal>
            </div>
        </div>
    );
}

export default App;
