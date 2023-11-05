import {configureStore} from "@reduxjs/toolkit";
import consultationReducer from './consultationSlice'
import primaryDiagnosticsReducer from './primaryDiagnosticsSlice.js'

export default configureStore({
    reducer: {
        consultationInfo: consultationReducer,
        primaryDiagnosticsInfo: primaryDiagnosticsReducer,
    }
})