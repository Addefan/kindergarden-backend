import {configureStore} from "@reduxjs/toolkit";
import consultationReducer from './consultationSlice'

export default configureStore({
    reducer: {
        consultationInfo: consultationReducer,
    }
})