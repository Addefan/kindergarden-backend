import React from "react";

const MyButton = ({children, ...props}) => {
    return (
        <button {...props} className={props.className + " " +
            `${props.className.includes('mybtn-not-active') ? 'mybtn-not-active': 'mybtn'}`}>{children}</button>
    )
}
export default MyButton