import {createSlice, createAsyncThunk} from "@reduxjs/toolkit";
import axios from "axios";
import {apiUrl} from "../utils/api.js";



export const primaryDiagnosticSignUp = createAsyncThunk(
    'primaryDiagnosticInfo/signUp',
    async function(fullInfo, {rejectWithValue, dispatch}){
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
            dispatch(clearPrimaryDiagnosticInfo());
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
        clearPrimaryDiagnosticInfo(state, action) {
            for (const key in state.primaryDiagnosticInfo) {
                state.primaryDiagnosticInfo[key] = key!=='child_age' ? "" : null
                console.log('я тут1')
            }
            console.log('я тут2')
        }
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
            state.loading = false

        },
    }
})

export const {addPrimaryDiagnosticInfo, clearPrimaryDiagnosticInfo} = primaryDiagnosticSlice.actions
export default primaryDiagnosticSlice.reducer