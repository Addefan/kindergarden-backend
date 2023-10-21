import MyButton from "./UI/button/MyButton";
import React from "react";
import {weekDays} from "../utils/mappers";

const SelectTime = ({available_times, activeDay, aheadModalSpecialist}) => {
    return (
        <div className="d-flex flex-wrap justify-content-center">
            {available_times.map((day) => {
                const fullDate = new Date(day?.date)
                return(
                    <>
                        {fullDate.getDay() === activeDay ?
                            <>
                                {day.timeslots.map((time, index) => (
                                    <MyButton onClick={() => aheadModalSpecialist()} key={index} variant="secondary" className="mybtn-time mybtn-time-active">
                                        {(new Date(time.start)).getHours()}:{(new Date(time.start)).getMinutes().toString().padStart(2, '0')}</MyButton>
                                ))}
                            </> :
                            ''}
                    </>
                )
                })}
        </div>
    )
}
export default SelectTime