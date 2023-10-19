import MyButton from "./UI/button/MyButton";
import React, {useState} from "react";
import SpecialistInfo from "./SpecialistInfo";
import MyModal from "./UI/modal/MyModal";

const SelectAvailableTime = ({info}) => {
    const [showModalConfirmTime, setShowModalConfirmTime] = useState(false)

    return (
        <div>
            {info?.map((specialist, index) => (
                <span key={index}>
                    <div className="d-flex justify-content-between">
                        <SpecialistInfo specialist={specialist} func={setShowModalConfirmTime}/>
                        <MyModal title={"Подтвердить запись на консультацию"}
                                 handleClose={() => setShowModalConfirmTime(false)}
                                 show={showModalConfirmTime}>
                            <div>Вы подтверждаете запись?</div>
                        </MyModal>
                    </div>
                    <hr/>
                </span>
            ))}
        </div>
    )
}
export default SelectAvailableTime