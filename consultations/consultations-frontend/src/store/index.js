import {configureStore} from "@reduxjs/toolkit";
import consultationReducer from './consultationSlice'
import primaryDiagnosticReducer from './primaryDiagnosticSlice.js'

export default configureStore({
    reducer: {
        consultationInfo: consultationReducer,
        primaryDiagnosticInfo: primaryDiagnosticReducer,
    }
})