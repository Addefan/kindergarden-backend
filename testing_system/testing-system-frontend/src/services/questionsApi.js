export async function fetchQuestions() {
  const test_id = document.querySelector('#test-id').textContent;
  return await fetch(`http://127.0.0.1:8000/testing_system/tests/${test_id}/questions/`, {
    method: "GET"
  })
}

export async function deleteQuestionApi(id) {
  const test_id = document.querySelector('#test-id').textContent;
  return await fetch(`http://127.0.0.1:8000/testing_system/tests/${test_id}/questions/${id}/`, {
    method: "DELETE"
  })
}

export async function addQuestionApi(text, type, variants, isRequired, order) {
  const test_id = document.querySelector('#test-id').textContent;
  const qType = type === "1" ? "select" : "multiselect";
  const question = {
    name: text, type: qType, variants: variants.map((v) => {
      delete v.id
      return v
    }), is_required: isRequired, order: order, test: test_id
  }
  return await fetch(`http://127.0.0.1:8000/testing_system/tests/${test_id}/questions/`, {
    method: "POST", headers: {
      "Content-Type": "application/json",
    }, body: JSON.stringify(question)
  });
}

export async function editQuestionApi(newQuestion) {
  const test_id = document.querySelector('#test-id').textContent;
  const question = {
    ...newQuestion, variants: newQuestion.variants.map((v) => {
      delete v.id
      return v
    })
  }
  return await fetch(`http://127.0.0.1:8000/testing_system/tests/${test_id}/questions/${newQuestion.id}/`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(question)
  })
}
