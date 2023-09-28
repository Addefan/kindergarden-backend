import MyButton from "./components/UI/button/MyButton";
import MyModal from "./components/UI/modal/MyModal";
import {useState} from "react";
import FormCreateConsultation from "./components/FormCreateConsultation";

function App() {
    const [showModalForm, setModalForm] = useState(false);
    const closeModal = () => {
        setModalForm(false)
    }
    const confirmModal = () => {
        // confirmData() TODO
        setModalForm(false)
    }

    return (
        <div className="App">
            <div className="text-center">
                <div className="col-12">
                    <MyButton className="center-block" onClick={() => setModalForm(true)}>
                        Запись на консультацию
                    </MyButton>
                    <MyModal title={"Заявление на консультацию"}
                             show={showModalForm}
                             handleClose={closeModal}
                             handleConfirm={confirmModal}
                    >
                        <FormCreateConsultation/>
                    </MyModal>
                </div>
            </div>
        </div>
    );
}

export default App;
