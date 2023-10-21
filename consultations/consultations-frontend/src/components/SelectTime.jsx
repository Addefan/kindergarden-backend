import MyButton from "./UI/button/MyButton";
import React from "react";
import {weekDays} from "../utils/mappers";
import {useDispatch, useSelector} from "react-redux";
import {addConsultationInfo} from "../store/consultationSlice";

const SelectTime = ({available_times, activeDay, specialistId}) => {
    const userInfo = useSelector(state => state.consultationInfo.consultationInfo)
    const dispatch = useDispatch()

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
                                              onClick={(e) => dispatch(addConsultationInfo([
                                                  {key: 'start_time', value: JSON.parse(e.target.value).start},
                                                  {key: 'end_time', value: JSON.parse(e.target.value).end},
                                                  {key: 'specialist', value: specialistId}])
                                              )}
                                              key={index} variant="secondary"
                                              className={`${userInfo.start_time === time.start && userInfo.specialist === specialistId ? 'mybtn-time-active': ''} mybtn-time`}>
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