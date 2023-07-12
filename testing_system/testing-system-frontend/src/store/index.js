import { configureStore } from "@reduxjs/toolkit"
import questions from "./questions.js";

export const store = configureStore({
  reducer: {
    questions
  },
})
