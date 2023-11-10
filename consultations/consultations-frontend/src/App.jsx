import React, {useEffect} from "react";
import {useDispatch} from "react-redux";
import {fetchAvailableTimes} from "./store/consultationSlice";
import {switchOpenedModal} from "./utils/switchOpenedModal.js";
import ConsultationModalsScenario from "./components/ConsultationScenario/ConsultationModalsScenario.jsx";
import PrimaryDiagnosticModalsScenario from "./components/PrimaryDiagnosticScenario/PrimaryDiagnosticModalsScenario.jsx";


function App() {
    const dispatch = useDispatch()

    useEffect(() => {
        dispatch(fetchAvailableTimes())
    }, [dispatch])

    const closeModalForm = (setCloseFunction) => {
        setCloseFunction(false)
    }

    const handleFinish = (apiEndpoint, userInfo, needClose, needOpen) => {
        dispatch(apiEndpoint(userInfo))
        switchOpenedModal(needClose, needOpen)
    }

    return (
        <div className="App">
            <div className="d-flex justify-content-center align-items-center vh-100 btn-gap">
                <ConsultationModalsScenario closeModalForm={closeModalForm} handleFinish={handleFinish}/>
                <PrimaryDiagnosticModalsScenario closeModalForm={closeModalForm} handleFinish={handleFinish}/>
            </div>
        </div>
    );
}

export default App;
