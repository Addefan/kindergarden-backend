import MyButton from "./UI/button/MyButton";
import React from "react";
import {weekDays} from "../utils/mappers";

const SelectDay = ({available_times, activeDate, changeActiveDate, leftRange, changeRange}) => {
    return (
        <div className="d-flex mb-3 justify-content-center align-items-center">
            <i className="bi bi-arrow-left-circle me-2" style={{fontSize: "25px"}} onClick={() => changeRange(leftRange-1)}></i>
            {available_times.slice(leftRange, leftRange + 6).map((day, index) => {
                {
                    const fullDate = new Date(day?.date)
                    return (
                        <MyButton key={index}
                                  onClick={() => changeActiveDate(fullDate.getDate())} variant="secondary"
                                  className={`mybtn-day ${activeDate === fullDate.getDate() ? "mybtn-day-active" : ""}`}>
                            {weekDays[fullDate.getDay()]} {fullDate.getDate()}</MyButton>
                    )
                }
            })}
            <i className="bi bi-arrow-right-circle ms-2" style={{fontSize: "25px"}} onClick={() => changeRange(leftRange + 1)}></i>
        </div>
    )
}
export default SelectDay