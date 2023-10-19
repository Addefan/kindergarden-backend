import MyButton from "./UI/button/MyButton";
import React from "react";
import {weekDays} from "../utils/mappers";

const SelectDay = ({specId, available_times, activeDay, changeActiveDay}) => {
    return (
        <div className="d-flex mb-3 justify-content-center">
            {available_times.map((days, index) => (
                <MyButton id={specId} key={index} onClick={() => changeActiveDay((new Date(days?.date)).getDay())} variant="secondary" className={`mybtn-day ${activeDay === (new Date(days?.date)).getDay() ? "mybtn-day-active" : ""}`}>
                    {weekDays[(new Date(days?.date)).getDay()]} {(new Date(days?.date)).getDate()}</MyButton>
            ))}
        </div>
    )
}
export default SelectDay