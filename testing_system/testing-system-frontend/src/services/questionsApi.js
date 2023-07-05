export async function fetchQuestions() {
  const response = await fetch("http://localhost:8000/questions", {
    method: "GET"
  });
  console.log('loading')
  return await response.json();
}

export async function deleteQuestionApi(id) {
  const response = await fetch(`http://localhost:8000/questions/${id}`, {
    method: "DELETE"
  })
  console.log('deleting')
  return await response.json()
}

export async function addQuestionApi(text, type) {
  const question = {
    text: text, type: type
  }
  const res = await fetch('http://localhost:8000/questions', {
    method: "POST", headers: {
      "Content-Type": "application/json",
    }, body: JSON.stringify(question)
  })
  return await res.json()
}
