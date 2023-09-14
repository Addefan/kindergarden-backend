import {createSlice} from "@reduxjs/toolkit"
import {addRangeApi, deleteRangeApi, editRangeApi, fetchRanges} from "../services/rangesApi.js";


const initialState = {
  isLoading: false,
  ranges: [],
}

export const ranges = createSlice({
  name: "ranges",
  initialState: initialState,
  reducers: {
    setLoading: (state, action) => {
      state.isLoading = action.payload
    },
    setResults: (state, action) => {
      state.ranges = action.payload
    }
  }
})

const { actions } = ranges;
export const { setLoading, setResults } = actions;

export const selectIsLoading = (state) => state.ranges.isLoading;
export const selectRanges= (state) => state.ranges.ranges;

export function loadRanges() {
  return async function (dispatch) {
    dispatch(ranges.actions.setLoading(true));
    const response = await fetchRanges();
    if (response.ok) {
      const data = await response.json()
      data.sort((a, b) => a.id > b.id ? 1 : -1)
      dispatch(ranges.actions.setResults(data));
    } else {
      console.log('error', response)
    }
    dispatch(ranges.actions.setLoading(false));
  }
}

export function deleteRange(id) {
  return async function (dispatch) {
    dispatch(ranges.actions.setLoading(true));
    const response = await deleteRangeApi(id);
    if (response.ok) {
    } else {
      console.log('error', response)
    }
    dispatch(ranges.actions.setLoading(false));
  }
}

export function addRange(from, to, adaptive_text, idAddedRange) {
    return async function (dispatch, getState) {
        dispatch(ranges.actions.setLoading(true));
        const response = await addRangeApi(from, to, adaptive_text);
        if (response.ok) {
            const data = await response.json()
            const currentRanges = selectRanges(getState()).filter((range) => range.id !== idAddedRange)
            dispatch(ranges.actions.setResults([...currentRanges, data]));
        } else {
            console.log('error', response)
        }
        dispatch(ranges.actions.setLoading(false));
    }
}

export function editRange(newRange){
  return async function(dispatch){
    dispatch(ranges.actions.setLoading(true));
    const response = await editRangeApi(newRange);
    if (response.ok){

    } else {
      console.log('error', response)
    }
    dispatch(ranges.actions.setLoading(false));
  }
}

export default ranges.reducer
