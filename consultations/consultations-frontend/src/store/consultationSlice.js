import {createSlice} from "@reduxjs/toolkit";
import {forEach} from "react-bootstrap/ElementChildren";

const consultationSlice = createSlice({
    name: 'consultationInfo',
    initialState: {
        consultationInfo: {
            full_name: "Диянов Амир Радикович",
            phone_number: "",
            email: "",
            child_age: null,
            reason: "",
            start_time: "",
            end_time: "",
            specialist: null
        }
    },
    reducers: {
        addConsultationInfo(state, action) {
            if (Array.isArray(action.payload)) {
                action.payload.forEach((element) => {
                    const {key, value} = element
                    if (state.consultationInfo[key] === value && (key === 'start_time' || key === 'end_time')) {
                        state.consultationInfo[key] = ""
                    }
                    else {
                        state.consultationInfo[key] = value
                    }
                })
            }
            else {
                const {key, value} = action.payload
                state.consultationInfo[key] = value
            }
        }
    }
})

export const {addConsultationInfo} = consultationSlice.actions
export default consultationSlice.reducer