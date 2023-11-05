import {createSlice} from "@reduxjs/toolkit";

const generalSlice = createSlice({
    name: 'generalSlice',
    initialState: {
        loading: false,
    },

})

export default generalSlice.reducer