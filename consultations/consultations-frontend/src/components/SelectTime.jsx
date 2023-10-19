import MyButton from "./UI/button/MyButton";
import React from "react";
import {weekDays} from "../utils/mappers";

const SelectTime = ({available_times}) => {
    return (
        <div className="d-flex flex-wrap justify-content-center">
            {available_times.map((days, index) => (
                <MyButton key={index} variant="secondary" className="mybtn-day mybtn-day-active">
                    {weekDays[(new Date(days?.date)).getDay()]} {(new Date(days?.date)).getDate()}</MyButton>
            ))}
        </div>
    )
}
export default SelectTime
// <MyButton variant="secondary" className="mybtn-time">19:30</MyButton>
// <MyButton variant="secondary"
//           className="mybtn-time mybtn-time-active">19:30</MyButton>
// <MyButton variant="secondary" className="mybtn-time">19:30</MyButton>
// <MyButton variant="secondary" className="mybtn-time">19:30</MyButton>
// <MyButton variant="secondary" className="mybtn-time">19:30</MyButton>
// <MyButton variant="secondary" className="mybtn-time">19:30</MyButton>
// <MyButton variant="secondary" className="mybtn-time">19:30</MyButton>
// <MyButton variant="secondary" className="mybtn-time">19:30</MyButton>
// <MyButton variant="secondary" className="mybtn-time">19:30</MyButton>
// <MyButton variant="secondary" className="mybtn-time">19:30</MyButton>