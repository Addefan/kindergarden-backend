import MyButton from "../UI/button/MyButton.jsx";
import MyModal from "../UI/modal/MyModal.jsx";
import FormUserInfo from "../SharedScenario/FormUserInfo/FormUserInfo.jsx";
import {
    addPrimaryDiagnosticInfo,
    primaryDiagnosticSignUp,
    clearPrimaryDiagnosticInfo
} from "../../store/primaryDiagnosticSlice.js";
import React, {useState} from "react";
import CompletingAppointment from "../SharedScenario/CompletingAppointment.jsx";
import {useSelector} from "react-redux";
import Loader from "../UI/loader/MyLoader.jsx";

const PrimaryDiagnosticModalsScenario = ({closeModalForm, handleFinish}) => {
    const [showModalFormPrimaryDiagnostic, setShowModalFormPrimaryDiagnostic] = useState(false);
    const [showFinishModalPrimaryDiagnostic, setShowFinishModalPrimaryDiagnostic] = useState(false)
    const primaryDiagnosticFullInfo = useSelector(state => state.primaryDiagnosticInfo.primaryDiagnosticInfo)
    const primaryDiagnosticError = useSelector(state => state.primaryDiagnosticInfo.error)
    const isLoading = useSelector(state => state.primaryDiagnosticInfo.loading)

    return (
        <div>
            <MyButton className="mybtn-active btn-size" style={{'height': '40px', 'width': '300px'}}
                      onClick={() => setShowModalFormPrimaryDiagnostic(true)}>
                Запись на первичную диагностику!
            </MyButton>
            <MyModal title={"Заявление на первичную диагностику"}
                     handleClose={() => closeModalForm(setShowModalFormPrimaryDiagnostic)}
                     size="lg"
                     show={showModalFormPrimaryDiagnostic}>
                {{
                    child1: <FormUserInfo
                        userInfo={primaryDiagnosticFullInfo}
                        addHandler={addPrimaryDiagnosticInfo}
                        submitModalForm={() => handleFinish(primaryDiagnosticSignUp, primaryDiagnosticFullInfo, setShowModalFormPrimaryDiagnostic, setShowFinishModalPrimaryDiagnostic, clearPrimaryDiagnosticInfo)}
                    />

                }}
            </MyModal>
            <MyModal title={"Подтверждение"}
                     handleClose={() => closeModalForm(setShowFinishModalPrimaryDiagnostic)}
                     show={showFinishModalPrimaryDiagnostic}>
                {{
                    child1: isLoading ? <Loader/> :
                        <CompletingAppointment error={primaryDiagnosticError} appointmentType='на первичную диагностику'
                                               closeFunction={() => closeModalForm(setShowFinishModalPrimaryDiagnostic)}/>,
                }}
            </MyModal>
        </div>
    )
}
export default PrimaryDiagnosticModalsScenario