import React from 'react';
import {useAvailableTimes} from "../hooks/availableTimes";
import MyButton from "./UI/button/MyButton";
import Loader from "./UI/loader/MyLoader";

const FormSelectTime = ({handleConfirm}) => {
    const {info, isLoading, isError} = useAvailableTimes()
    return (
        <div>
            {isLoading  &&
                <div style={{marginBottom: "10px"}}>
                    <Loader/>
                </div>}
            {!isLoading &&
                <>
                        {info?.map((spec) => (
                            <>
                            <div className="d-flex justify-content-between">
                                <div className="d-flex flex-column justify-content-center">
                                    <h4>{spec.first_name} {spec.last_name}</h4>
                                    <span>Психолог</span>
                                    <span>Стаж работы 10 лет</span>
                                </div>
                                <div className="d-flex flex-column" style={{maxWidth: "350px"}}>
                                    <div className="d-flex mb-3 justify-content-center">
                                        <MyButton variant="secondary" className="mybtn-day mybtn-day-active">Пн
                                            04</MyButton>
                                        <MyButton variant="secondary" className="mybtn-day">Вт 05</MyButton>
                                        <MyButton variant="secondary" className="mybtn-day">Ср 06</MyButton>
                                        <MyButton variant="secondary" className="mybtn-day">Чт 07</MyButton>
                                        <MyButton variant="secondary" className="mybtn-day">Пт 08</MyButton>
                                        <MyButton variant="secondary" className="mybtn-day">Сб 09</MyButton>
                                        <MyButton variant="secondary" className="mybtn-day">Вс 10</MyButton>
                                    </div>
                                    <div className="d-flex flex-wrap justify-content-center">
                                        <MyButton variant="secondary" className="mybtn-time">19:30</MyButton>
                                        <MyButton variant="secondary"
                                                  className="mybtn-time mybtn-time-active">19:30</MyButton>
                                        <MyButton variant="secondary" className="mybtn-time">19:30</MyButton>
                                        <MyButton variant="secondary" className="mybtn-time">19:30</MyButton>
                                        <MyButton variant="secondary" className="mybtn-time">19:30</MyButton>
                                        <MyButton variant="secondary" className="mybtn-time">19:30</MyButton>
                                        <MyButton variant="secondary" className="mybtn-time">19:30</MyButton>
                                        <MyButton variant="secondary" className="mybtn-time">19:30</MyButton>
                                        <MyButton variant="secondary" className="mybtn-time">19:30</MyButton>
                                        <MyButton variant="secondary" className="mybtn-time">19:30</MyButton>
                                    </div>
                                </div>
                            </div>
                            <hr/>
                            </>
                        ))}
                </>
            }
        </div>
    );
};

export default FormSelectTime;