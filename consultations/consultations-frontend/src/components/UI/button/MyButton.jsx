import React from "react";
import "./styles.css"
const MyButton = ({children, ...props}) => {
    return (
        <button {...props} className={props.className + " " +
            `${props.className.includes('mybtn-not-active') ? 'mybtn-not-active': 'mybtn'}`}>{children}</button>
    )
}
export default MyButton