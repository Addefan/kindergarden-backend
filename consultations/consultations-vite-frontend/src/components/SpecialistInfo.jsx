import React, {useState} from "react";
import SelectDay from "./SelectDay";
import SelectTime from "./SelectTime";
import {weekDays} from "../utils/mappers.js";

const SpecialistInfo = ({specialist}) => {
    const defaultDate = new Date().getDate() + 1
    const [leftRange, setLeftRange] = useState(0)
    const [activeDate, setActiveDate] = useState(
        new Date().getDay() === 5
            ? defaultDate + 2
            : new Date().getDay() === 6
                ? defaultDate + 1
                : defaultDate
    );
    console.log(activeDate, new Date().getDay())
    const changeActiveDate = (activeDate) => {
        setActiveDate(activeDate)
    }
    const changeRange = (leftRange) => {
        if (leftRange >= 0 && ((leftRange + 6) < specialist.available_times.length)){
            setLeftRange(leftRange)
        }
    }

    return (
        <>
            <div className="d-flex flex-column justify-content-center">
                <h4>{specialist.first_name} {specialist.last_name} {specialist.patronymic}</h4>
                <span>{specialist.position}</span>
                <span>Стаж работы {specialist.overall_exp_years_count} год</span>
            </div>
            <div className="d-flex flex-column" style={{width: "400px"}}>
                <SelectDay available_times={specialist.available_times} activeDate={activeDate}
                           changeActiveDate={changeActiveDate} spcecialistId={specialist.id} leftRange={leftRange} changeRange={changeRange}/>
                <SelectTime available_times={specialist.available_times} activeDate={activeDate}
                            specialistId={specialist.id}/>
            </div>
        </>
    )
}
export default SpecialistInfo
