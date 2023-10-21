import React, {useState} from "react";
import SelectDay from "./SelectDay";
import SelectTime from "./SelectTime";

const SpecialistInfo = ({specialist, aheadModalSpecialist}) => {
    const [activeDay, setActiveDay] = useState(() => new Date().getDay() + 1)

    const changeActiveDay = (activeDay) => {
        setActiveDay(activeDay)
    }
    return (
        <>
            <div className="d-flex flex-column justify-content-center">
                <h4>{specialist.first_name} {specialist.last_name}</h4>
                <span>Психолог</span>
                <span>Стаж работы 10 лет</span>
            </div>
            <div className="d-flex flex-column" style={{maxWidth: "350px"}}>
                <SelectDay available_times={specialist.available_times} activeDay={activeDay}
                           changeActiveDay={changeActiveDay}/>
                <SelectTime available_times={specialist.available_times} activeDay={activeDay} aheadModalSpecialist={aheadModalSpecialist}/>
            </div>
        </>
    )
}
export default SpecialistInfo
