import MyButton from "./UI/button/MyButton";
import React from "react";
import {weekDays} from "../utils/mappers";
import {useDispatch, useSelector} from "react-redux";
import {addConsultationInfo, addConsultationTime} from "../store/consultationSlice";

const SelectTime = ({available_times, activeDay, specialistId}) => {
    const consultationFullInfo = useSelector(state => state.consultationInfo.consultationInfo)
    const dispatch = useDispatch()

    const clickedButton = (e) => {
        dispatch(addConsultationTime(
            [
                {key: 'start_time', value: JSON.parse(e.target.value).start},
                {key: 'end_time', value: JSON.parse(e.target.value).end}
            ]
        ))
        dispatch(addConsultationInfo({key: 'specialist', value: specialistId}))
    }

    return (
        <div className="d-flex flex-wrap justify-content-center">
            {available_times.map((day) => {
                const fullDate = new Date(day?.date)
                return(
                    <>
                        {fullDate.getDay() === activeDay ?
                            <>
                                {day.timeslots.map((time, index) => (
                                    <MyButton value={JSON.stringify(time)}
                                              onClick={(e) => clickedButton(e)}
                                              key={index} variant="secondary"
                                              className={`${consultationFullInfo.start_time === time.start && 
                                                            consultationFullInfo.specialist === specialistId ? 
                                                            'mybtn-time-active': ''} mybtn-time`}>
                                              {(new Date(time.start)).getHours()}:{(new Date(time.start)).getMinutes().toString().padStart(2, '0')}
                                    </MyButton>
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