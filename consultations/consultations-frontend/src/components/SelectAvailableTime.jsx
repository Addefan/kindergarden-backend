import MyButton from "./UI/button/MyButton";
import React, {useState} from "react";
import SpecialistInfo from "./SpecialistInfo";
import MyModal from "./UI/modal/MyModal";

const SelectAvailableTime = ({info, aheadModalSpecialist}) => {

    return (
        <div>
            {info?.map((specialist, index) => (
                <span key={index}>
                    <div className="d-flex justify-content-between">
                        <SpecialistInfo specialist={specialist} aheadModalSpecialist={aheadModalSpecialist}/>
                    </div>
                    <hr/>
                </span>
            ))}
        </div>
    )
}
export default SelectAvailableTime