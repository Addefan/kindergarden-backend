import {createSlice, createAsyncThunk} from "@reduxjs/toolkit";
import axios from "axios";
import {apiUrl} from "../utils/api.js";



export const primaryDiagnosticSignUp = createAsyncThunk(
    'primaryDiagnosticInfo/signUp',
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


const primaryDiagnosticSlice = createSlice({
    name: 'primaryDiagnosticInfo',
    initialState: {
        primaryDiagnosticInfo: {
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
        addPrimaryDiagnosticInfo(state, action) {
            const {key, value} = action.payload
            state.primaryDiagnosticInfo[key] = value
        },
    },
    extraReducers: {
        [primaryDiagnosticSignUp.pending]: (state, action) => {
            state.loading = true
        },
        [primaryDiagnosticSignUp.fulfilled]: (state, action) => {
            state.loading = false
        },
        [primaryDiagnosticSignUp.rejected]: (state, action) => {
            state.error = action.payload
        },
    }
})

export const {addPrimaryDiagnosticInfo} = primaryDiagnosticSlice.actions
export default primaryDiagnosticSlice.reducer