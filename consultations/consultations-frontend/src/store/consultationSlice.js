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
            const {key, value} = action.payload
            state.consultationInfo[key] = value
        },
        addConsultationTime(state, action) {
            action.payload.forEach((element) => {
                const {key, value} = element
                if (state.consultationInfo[key] === value) {
                    state.consultationInfo[key] = ""
                }
                else {
                    state.consultationInfo[key] = value
                }
            })
        }
    }
})

export const {addConsultationInfo, addConsultationTime} = consultationSlice.actions
export default consultationSlice.reducer