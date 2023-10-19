import MyButton from "./UI/button/MyButton";
import React from "react";
import SpecialistInfo from "./SpecialistInfo";
import SelectDay from "./SelectDay";
import SelectTime from "./SelectTime";

const SelectAvailableTime = ({info}) => {

    return (
        <div>
            {info?.map((specialist) => (
                <>
                    <div className="d-flex justify-content-between">
                        <SpecialistInfo specialist={specialist}/>
                        <div className="d-flex flex-column" style={{maxWidth: "350px"}}>
                            <SelectDay available_times={specialist.available_times}/>
                            <SelectTime available_times={specialist.available_times}/>
                        </div>
                    </div>
                    <hr/>
                </>
            ))}
        </div>
    )
}
export default SelectAvailableTime