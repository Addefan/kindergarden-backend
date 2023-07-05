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

export async function addQuestionApi(text, type) {
  const question = {
    text: text, type: type
  }
  return await fetch('http://localhost:8000/questions', {
    method: "POST", headers: {
      "Content-Type": "application/json",
    }, body: JSON.stringify(question)
  });
}
