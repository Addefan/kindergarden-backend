import React from 'react'
import ReactDOM from 'react-dom/client'
import {Provider} from "react-redux"
import CreateQuestions from './containers/CreateQuestions.jsx'
import {store} from './store'
import './index.css'
import {InterpretationRanges} from "./containers/InterpretationRanges.jsx";


ReactDOM.createRoot(document.getElementById('root')).render(
  <Provider store={store}>
    <CreateQuestions/>
    <InterpretationRanges/>
  </Provider>
)
