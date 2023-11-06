import MyButton from "../UI/button/MyButton.jsx";
import React, {useState} from "react";
import MyModal from "../UI/modal/MyModal.jsx";
import FormUserInfo from "../SharedScenario/FormUserInfo/FormUserInfo.jsx";
import {addConsultationInfo, selectAvailableTimes, clearConsultationInfo} from "../../store/consultationSlice.js";
import {modalCloseOpen} from "../../utils/modalCloseOpen.js";
import FormSelectSpecialist from "./FormSelectSpecialist.jsx";
import ConfirmConsultation from "./ConfirmConsultation.jsx";
import CompletingAppointment from "../SharedScenario/CompletingAppointment.jsx";
import {useSelector} from "react-redux";
import Loader from "../UI/loader/MyLoader.jsx";

const ConsultationModalsScenario = ({closeModalForm, handleFinish}) => {
    const [showModalFormConsultation, setShowModalFormConsultation] = useState(false);
    const [showModalSpecialist, setShowModalSpecialist] = useState(false);
    const [showModalConfirmConsultation, setShowModalConfirmConsultation] = useState(false)
    const [showFinishModalConsultation, setShowFinishModalConsultation] = useState(false)
    const consultationFullInfo = useSelector(state => state.consultationInfo.consultationInfo)
    const consultationIsLoading = useSelector(state => state.consultationInfo.loading)
    const consultationError = useSelector(state => state.consultationInfo.error)
    const isLoading = useSelector(state => state.consultationInfo.loading)

    return (
        <div>
            <MyButton className="mybtn-active btn-size"
                      onClick={() => setShowModalFormConsultation(true)}>
                Запись на консультацию!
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
                    child3: <MyButton onClick={() => handleFinish(selectAvailableTimes,consultationFullInfo, setShowModalConfirmConsultation, setShowFinishModalConsultation, clearConsultationInfo)}
                                      className="mybtn-active w-25">Подтвердить</MyButton>
                }}
            </MyModal>
            <MyModal title={"Подтверждение"}
                     handleClose={() => closeModalForm(setShowFinishModalConsultation)}
                     show={showFinishModalConsultation}>
                {{
                    child1: isLoading ? <Loader/> :
                        <CompletingAppointment error={consultationError} forType='на консультацию'
                                                   closeFunction={() => closeModalForm(setShowFinishModalConsultation)}/>,
                }}
            </MyModal>
        </div>
    )
}
export default ConsultationModalsScenario