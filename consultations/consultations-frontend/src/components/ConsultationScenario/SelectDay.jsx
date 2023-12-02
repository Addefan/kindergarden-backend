import MyButton from "../UI/button/MyButton.jsx";
import React from "react";
import {weekDays} from "../../utils/mappers.js";
import LeftArrow from "../UI/svg/LeftArrow.jsx";
import RightArrow from "../UI/svg/RightArrow.jsx";

const SelectDay = ({available_times, activeDate, changeActiveDate, leftRange, changeRange}) => {
    return (
        <div className="d-flex mb-3 justify-content-center align-items-center">
            <LeftArrow changeRange={changeRange} leftRange={leftRange}/>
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
            <RightArrow changeRange={changeRange} leftRange={leftRange}/>
        </div>
    )
}
export default SelectDay