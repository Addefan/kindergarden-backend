import React from "react";

export function getErrors(error) {
    if (error === "age") {
        return <p>Возраст от 0 до 8</p>;
    } else if (error === "number") {
        return <p>Введите корректный номер с +7</p>;
    } else {
        return null;
    }
}

export function validationData(e, userInfo, validationError) {
    e.preventDefault()
    let errors = validationError
    let hasError = false
    if (Number(userInfo.child_age) > 8) {
        errors = ({...errors, isChild: false})
        hasError = true
    }
    else {
        errors = ({...errors, isChild: true})
    }
    if (userInfo.phone_number.includes('+7') &&
        userInfo.phone_number.length === 12) {
        errors = ({...errors, isNumber: true})
    }
    else {
        errors = ({...errors, isNumber: false})
        hasError = true
    }
    return {errors, hasError}

    // if (!hasError) {
    //     setValidationError({})
    //     return
    // }
    // else {
    //     setValidationError(errors)
    // }
}