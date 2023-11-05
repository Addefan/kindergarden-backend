import {createSlice, createAsyncThunk} from "@reduxjs/toolkit";
import axios from "axios";
import {apiUrl} from "../utils/api.js";



export const primaryDiagnosticsSignUp = createAsyncThunk(
    'primaryDiagnosticsInfo/signUp',
    async function(fullInfo, {rejectWithValue}){
        const urlAvailableTimes = `${apiUrl}/primaryDiagnostics/`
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


const primaryDiagnosticsSlice = createSlice({
    name: 'primaryDiagnosticsInfo',
    initialState: {
        primaryDiagnosticsInfo: {
            full_name: "",
            phone_number: "",
            email: "",
            child_age: null,
            reason: "",
        },
        loading: false,
        error: false
    },
    reducers: {
        addPrimaryDiagnosticsInfo(state, action) {
            const {key, value} = action.payload
            state.consultationInfo[key] = value
        },
    },
    extraReducers: {
        [primaryDiagnosticsSignUp.pending]: (state, action) => {
            state.loading = true
        },
        [primaryDiagnosticsSignUp.fulfilled]: (state, action) => {
            state.loading = false
        },
        [primaryDiagnosticsSignUp.rejected]: (state, action) => {
            state.error = action.payload
        },
    }
})

export const {addPrimaryDiagnosticsInfo} = primaryDiagnosticsSlice.actions
export default primaryDiagnosticsSlice.reducer