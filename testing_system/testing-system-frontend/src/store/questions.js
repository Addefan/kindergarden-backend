import {createSlice} from "@reduxjs/toolkit"
import {addQuestionApi, deleteQuestionApi, fetchQuestions} from "../services/questionsApi.js";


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
    getResults: (state, action) => {
      return state.results
    }
  }
})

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

export function deleteQuestion(id) {
  return async function (dispatch) {
    dispatch(questions.actions.setLoading(true));
    await deleteQuestionApi(id);
    const result = await fetchQuestions();
    dispatch(questions.actions.setResults(result));
    dispatch(questions.actions.setLoading(false));
  }
}

export function addQuestion(text, type){
  return async function (dispatch) {
    dispatch(questions.actions.setLoading(true));
    await addQuestionApi(text, type);
    const result = await fetchQuestions();
    dispatch(questions.actions.setResults(result));
    dispatch(questions.actions.setLoading(false));
  }
}

export default questions.reducer
