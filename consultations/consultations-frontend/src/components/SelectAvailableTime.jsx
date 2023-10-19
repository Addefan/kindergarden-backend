import MyButton from "./UI/button/MyButton";
import React, {useState} from "react";
import SpecialistInfo from "./SpecialistInfo";
import SelectDay from "./SelectDay";
import SelectTime from "./SelectTime";

const SelectAvailableTime = ({info}) => {

    return (
        <div>
            {info?.map((specialist, index) => (
                <span key={index}>
                    <div className="d-flex justify-content-between">
                        <SpecialistInfo specialist={specialist}/>
                    </div>
                    <hr/>
                </span>
            ))}
        </div>
    )
}
export default SelectAvailableTime