import React from 'react';
import {useAvailableTimes} from "../hooks/availableTimes";
import MyButton from "./UI/button/MyButton";
import Loader from "./UI/loader/MyLoader";
import SelectAvailableTime from "./SelectAvailableTime";

const FormSelectSpecialist = ({aheadModalSpecialist}) => {
    const {info, isLoading, isError} = useAvailableTimes()
    return (
        <div>
            {isLoading  && <Loader/>}
            {!isLoading && <SelectAvailableTime info={info} aheadModalSpecialist={aheadModalSpecialist}/>}
        </div>
    );
};

export default FormSelectSpecialist;