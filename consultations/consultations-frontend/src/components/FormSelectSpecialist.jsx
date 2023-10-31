import React from 'react';
import Loader from "./UI/loader/MyLoader";
import {useSelector} from "react-redux";
import SpecialistInfo from "./SpecialistInfo";

const FormSelectSpecialist = () => {
    const info = useSelector(state => state.consultationInfo.availableTimes)
    const isLoading = useSelector(state => state.consultationInfo.loading)

    return (
        <div>
            {isLoading  && <Loader/>}
            {!isLoading &&
                <>
                    {info?.map((specialist, index) => (
                    <span key={index}>
                        <div className="d-flex justify-content-between">
                            <SpecialistInfo specialist={specialist}/>
                        </div>
                        {info.length - 1 !== index && <hr/>}
                    </span>))
                    }
                </>
            }
        </div>
    );
};

export default FormSelectSpecialist;