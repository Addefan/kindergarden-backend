import { createSlice } from "@reduxjs/toolkit"
import {fetchQuestions} from "../services/questions.js";


const initialState = {
  isLoading: false,
  results: [],
}

export const questions = createSlice({
  name: "questions",
  initialState,
  reducers: {
    setLoading: (state, action) => {
      state.isLoading = action.payload
    },
    setResults: (state, action) => {
      state.results = action.payload
    },
  }
})

export const { setLoading } = questions.actions

export const selectIsLoading = (state) => state.questions.isLoading
export const selectResults = (state) => state.questions.results

export function loadQuestions() {
  return async function (dispatch) {
    dispatch(questions.actions.setLoading(true));
    const results = await fetchQuestions();
    dispatch(questions.actions.setResults(results));
    dispatch(questions.actions.setLoading(false));
  }
}

export default questions.reducer
