import MyButton from "./UI/button/MyButton";
import React, {useState} from "react";
import SpecialistInfo from "./SpecialistInfo";
import MyModal from "./UI/modal/MyModal";

const SelectAvailableSpecialist = ({info, aheadModalSpecialist}) => {

    return (
        <>
            {info?.map((specialist, index) => (
                <span key={index}>
                    <div className="d-flex justify-content-between">
                        <SpecialistInfo specialist={specialist} aheadModalSpecialist={aheadModalSpecialist}/>
                    </div>
                    {info.length - 1 !== index && <hr/>}
                </span>
            ))}
        </>
    )
}
export default SelectAvailableSpecialist