import React from "react";

const SpecialistInfo = ({specialist}) => {
    return (
        <div className="d-flex flex-column justify-content-center">
            <h4>{specialist.first_name} {specialist.last_name}</h4>
            <span>Психолог</span>
            <span>Стаж работы 10 лет</span>
        </div>
    )
}
export default SpecialistInfo
