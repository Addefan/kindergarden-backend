import MyButton from "./UI/button/MyButton";
import React from "react";

const SelectTime = ({available_times}) => {
    return (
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
    )
}
export default SelectTime