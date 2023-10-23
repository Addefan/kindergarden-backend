import React, {useState} from "react";
import SelectDay from "./SelectDay";
import SelectTime from "./SelectTime";

const SpecialistInfo = ({specialist}) => {
    const todayDayNumber = new Date().getDate()
    const [activeDay, setActiveDay] = useState(() => todayDayNumber === 6 || todayDayNumber === 0 ? 1 : todayDayNumber)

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
            <div className="d-flex flex-column" style={{width: "400px"}}>
                <SelectDay available_times={specialist.available_times} activeDay={activeDay}
                           changeActiveDay={changeActiveDay} spcecialistId={specialist.id}/>
                <SelectTime available_times={specialist.available_times} activeDay={activeDay}
                            specialistId={specialist.id}/>
            </div>
        </>
    )
}
export default SpecialistInfo
