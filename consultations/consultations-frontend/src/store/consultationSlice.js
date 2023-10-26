import {createSlice, createAsyncThunk} from "@reduxjs/toolkit";
import axios from "axios";


export const fetchAvailableTimes = createAsyncThunk(
    'consultationInfo/fetchAvailableTimes',
    async function(_, {rejectWithValue}){
        const urlAvailableTimes = 'https://ds.ya.uenv.ru/api/v1/consultations/availableTimes'
        const headers = {
            'Content-Type': 'application/json',
            'accept': 'application/json',
            'Authorization': 'Token 10686067dce929fa077791ca410fc0f8783d9892'
        }
        try {
            const response = await axios(
                {
                    method: 'get',
                    url: urlAvailableTimes,
                    headers
                }
            )
            return response.data
        }
        catch (e) {
            return rejectWithValue(e.message)
        }
    }
)

export const selectAvailableTimes = createAsyncThunk(
    'consultationInfo/selectAvailableTimes',
    async function(fullInfo, {rejectWithValue}){
        const urlAvailableTimes = 'https://ds.ya.uenv.ru/api/v1/consultations/'
        const headers = {
            'Content-Type': 'application/json',
            'accept': 'application/json',
        }
        try {
            const response = await axios(
                {
                    method: 'post',
                    url: urlAvailableTimes,
                    headers,
                    data: fullInfo,
                }
            )
            return response.data
        }
        catch (e) {
            return rejectWithValue(e.message)
        }
    }
)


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
        },
        availableTimes: [],
        specialists: {},
        loading: false,
        error: false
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
    },
    extraReducers: {
        [fetchAvailableTimes.pending]: (state, action) => {
            state.loading = true
        },
        [fetchAvailableTimes.fulfilled]: (state, action) => {
            state.availableTimes = action.payload
            console.log(action.payload)
            action.payload.forEach((specialist) =>
            {
                state.specialists[specialist.id] = {first_name: specialist.first_name, last_name: specialist.last_name}
            })
            state.loading = false
        },
        [fetchAvailableTimes.rejected]: (state, action) => {
            state.error = action.payload
        },
        [selectAvailableTimes.pending]: (state, action) => {
            state.loading = true
        },
        [selectAvailableTimes.fulfilled]: (state, action) => {
            state.loading = false
        },
        [selectAvailableTimes.rejected]: (state, action) => {
            state.error = action.payload
        },
    }
})

export const {addConsultationInfo, addConsultationTime} = consultationSlice.actions
export default consultationSlice.reducer