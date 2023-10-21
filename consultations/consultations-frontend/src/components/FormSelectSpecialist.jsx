import React from 'react';
import {useAvailableTimes} from "../hooks/availableTimes";
import MyButton from "./UI/button/MyButton";
import Loader from "./UI/loader/MyLoader";
import SelectAvailableSpecialist from "./SelectAvailableSpecialist";

const FormSelectSpecialist = () => {
    const {info, isLoading, isError} = useAvailableTimes()
    return (
        <div>
            {isLoading  && <Loader/>}
            {!isLoading && <SelectAvailableSpecialist info={info}/>}
        </div>
    );
};

export default FormSelectSpecialist;