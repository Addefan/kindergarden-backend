export async function fetchQuestions() {
  return await fetch("http://localhost:8000/questions", {
    method: "GET"
  })
}

export async function deleteQuestionApi(id) {
  return await fetch(`http://localhost:8000/questions/${id}`, {
    method: "DELETE"
  })
}

export async function addQuestionApi(text, type, variants, isRequired, order) {
  const question = {
    text: text, type: type, variants: variants, isRequired: isRequired, order: order
  }
  return await fetch('http://localhost:8000/questions', {
    method: "POST", headers: {
      "Content-Type": "application/json",
    }, body: JSON.stringify(question)
  });
}

export async function editQuestionApi(newQuestion) {
  return await fetch(`http://localhost:8000/questions/${newQuestion.id}`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(newQuestion)
  })
}
