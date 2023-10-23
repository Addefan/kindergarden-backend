import React, {useState} from "react";
import SelectDay from "./SelectDay";
import SelectTime from "./SelectTime";

const SpecialistInfo = ({specialist}) => {
    const defaultDate = new Date().getDate() + 1
    console.log(defaultDate)
    const [activeDate, setActiveDate] = useState(defaultDate)

    const changeActiveDate = (activeDate) => {
        setActiveDate(activeDate)
    }
    return (
        <>
            <div className="d-flex flex-column justify-content-center">
                <h4>{specialist.first_name} {specialist.last_name}</h4>
                <span>Психолог</span>
                <span>Стаж работы 10 лет</span>
            </div>
            <div className="d-flex flex-column" style={{width: "400px"}}>
                <SelectDay available_times={specialist.available_times} activeDate={activeDate}
                           changeActiveDate={changeActiveDate} spcecialistId={specialist.id}/>
                <SelectTime available_times={specialist.available_times} activeDate={activeDate}
                            specialistId={specialist.id}/>
            </div>
        </>
    )
}
export default SpecialistInfo
