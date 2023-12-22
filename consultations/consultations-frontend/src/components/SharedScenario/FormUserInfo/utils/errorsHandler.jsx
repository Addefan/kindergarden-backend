import React from "react";

export function getErrors(error) {
    if (error === "number") {
        return <p>Введите номер телефона с +7</p>;
    } else {
        return null;
    }
}

export function validationData(userInfo, validationError) {
    let errors = validationError
    let hasError = false
    if (userInfo.phone_number.includes('+7') &&
        userInfo.phone_number.length === 12) {
        errors = ({...errors, isNumber: true})
    }
    else {
        errors = ({...errors, isNumber: false})
        hasError = true
    }
    return {errors, hasError}
}