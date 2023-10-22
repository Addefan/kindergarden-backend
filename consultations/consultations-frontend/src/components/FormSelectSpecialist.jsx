import React from 'react';
import {useAvailableTimes} from "../hooks/availableTimes";
import MyButton from "./UI/button/MyButton";
import Loader from "./UI/loader/MyLoader";
import SelectAvailableSpecialist from "./SelectAvailableSpecialist";
import {useDispatch, useSelector} from "react-redux";

const FormSelectSpecialist = () => {
    // const {info, isLoading, isError} = useAvailableTimes()
    const info = useSelector(state => state.consultationInfo.availableTimes)
    const isLoading = useSelector(state => state.consultationInfo.loading)

    return (
        <div>
            {isLoading  && <Loader/>}
            {!isLoading && <SelectAvailableSpecialist info={info}/>}
        </div>
    );
};

export default FormSelectSpecialist;