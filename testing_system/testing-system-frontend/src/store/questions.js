import {createSlice} from "@reduxjs/toolkit"
import {addQuestionApi, deleteQuestionApi, editQuestionApi, fetchQuestions} from "../services/questionsApi.js";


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
    }
  }
})

const { actions, reducer } = questions
export const { setLoading, setResults } = actions

export const selectIsLoading = (state) => state.questions.isLoading
export const selectResults = (state) => state.questions.results

export function loadQuestions() {
  return async function (dispatch) {
    dispatch(questions.actions.setLoading(true));
    const response = await fetchQuestions();
    if (response.ok) {
      const data = await response.json()
      dispatch(questions.actions.setResults(data));
    } else {
      console.log('error', response)
    }
    dispatch(questions.actions.setLoading(false));
  }
}

export function deleteQuestion(id) {
  return async function (dispatch, getState) {
    dispatch(questions.actions.setLoading(true));
    const response = await deleteQuestionApi(id);
    if (response.ok) {
      const response = await fetchQuestions();
      const result = await response.json();
      dispatch(questions.actions.setResults(result));
    } else {
      console.log('error', response)
    }
    dispatch(questions.actions.setLoading(false));
  }
}

export function addQuestion(text, type, variants, isRequired, order) {
  return async function (dispatch) {
    dispatch(questions.actions.setLoading(true));
    const response = await addQuestionApi(text, type, variants, isRequired, order);
    if (response.ok) {
      const response = await fetchQuestions();
      const result = await response.json();
      dispatch(questions.actions.setResults(result));
    } else {
      console.log('error', response)
    }
    dispatch(questions.actions.setLoading(false));
  }
}

export function editQuestion(newQuestion){
  return async function(dispatch, getState){
    dispatch(questions.actions.setLoading(true));
    const response = await editQuestionApi(newQuestion);
    if (response.ok){
      const response = await fetchQuestions();
      const result = await response.json();
      dispatch(questions.actions.setResults(result));
    } else {
      console.log('error', response)
    }
    dispatch(questions.actions.setLoading(false));
  }
}

export default questions.reducer
