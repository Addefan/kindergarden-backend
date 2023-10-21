import {createSlice} from "@reduxjs/toolkit";

const consultationSlice = createSlice({
    name: 'consultationInfo',
    initialState: {
        consultationInfo: {
            full_name: "Диянов Амир Радикович",
            phone_number: "",
            email: "",
            child_age: null,
            reason: "",
            start_time: null,
            end_time: null,
            specialist: null
        }
    },
    reducers: {
        addConsultationInfo(state, action) {
            const {key, value} = action.payload
            state.consultationInfo[key] = value
        }
    }
})

export const {addConsultationInfo} = consultationSlice.actions
export default consultationSlice.reducer