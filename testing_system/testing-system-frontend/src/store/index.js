import { configureStore } from "@reduxjs/toolkit"
import questions from "./questions.js";
import ranges from "./ranges.js";

export const store = configureStore({
  reducer: {
    questions,
    ranges
  },
})
