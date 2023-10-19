import MyButton from "./UI/button/MyButton";
import React from "react";
import {weekDays} from "../utils/mappers";

const SelectDay = ({available_times}) => {
    console.log((new Date(available_times[0]?.date)).getDay())

    return (
        <div className="d-flex mb-3 justify-content-center">
            {available_times.map((days) => (
                <MyButton variant="secondary" className="mybtn-day mybtn-day-active">
                    {weekDays[(new Date(days?.date)).getDay()]} {(new Date(days?.date)).getDate()}</MyButton>
            ))}
        </div>
    )
}
export default SelectDay

// <MyButton variant="secondary" className="mybtn-day mybtn-day-active">Пн 04</MyButton>
// <MyButton variant="secondary" className="mybtn-day">Вт 05</MyButton>
// <MyButton variant="secondary" className="mybtn-day">Ср 06</MyButton>
// <MyButton variant="secondary" className="mybtn-day">Чт 07</MyButton>
// <MyButton variant="secondary" className="mybtn-day">Пт 08</MyButton>
// <MyButton variant="secondary" className="mybtn-day">Сб 09</MyButton>
// <MyButton variant="secondary" className="mybtn-day">Вс 10</MyButton>