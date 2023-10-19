import MyButton from "./UI/button/MyButton";
import React from "react";
import {weekDays} from "../utils/mappers";

const SelectDay = ({available_times, activeDay, changeActiveDay}) => {
    return (
        <div className="d-flex mb-3 justify-content-center">
            {available_times.map((day, index) => {
                {
                    const fullDate = new Date(day?.date)
                    return (
                        <MyButton key={index}
                                  onClick={() => changeActiveDay(fullDate.getDay())} variant="secondary"
                                  className={`mybtn-day ${activeDay === fullDate.getDay() ? "mybtn-day-active" : ""}`}>
                            {weekDays[fullDate.getDay()]} {fullDate.getDate()}</MyButton>
                    )
                }

            })}
        </div>
    )
}
export default SelectDay