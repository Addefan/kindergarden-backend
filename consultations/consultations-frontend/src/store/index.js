import {configureStore} from "@reduxjs/toolkit";
import consultationReducer from './consultationSlice'
import primaryDiagnosticReducer from './primaryDiagnosticSlice.js'
import generalReducer from './generalSlice.js'

export default configureStore({
    reducer: {
        general: generalReducer,
        consultationInfo: consultationReducer,
        primaryDiagnosticInfo: primaryDiagnosticReducer,
    }
})