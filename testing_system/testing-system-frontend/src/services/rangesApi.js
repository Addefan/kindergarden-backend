
export async function fetchRanges() {
  const test_id = document.querySelector('#test-id').textContent;
  return await fetch(`/testing_system/tests/${test_id}/ranges/`, {
    method: "GET"
  })
}

export async function deleteRangeApi(id) {
  const test_id = document.querySelector('#test-id').textContent;
  return await fetch(`http://127.0.0.1:8000/testing_system/tests/${test_id}/ranges/${id}/`, {
    method: "DELETE"
  })
}

export async function addRangeApi(score_from, score_to, interpretation_text) {
  const test_id =  document.querySelector('#test-id').textContent;
  const range = {
    score_from, score_to, interpretation_text, test: test_id
  }
  return await fetch(`/testing_system/tests/${test_id}/ranges/`, {
    method: "POST", headers: {
      "Content-Type": "application/json",
    }, body: JSON.stringify(range)
  });
}

export async function editRangeApi(newRange) {
  const test_id = document.querySelector('#test-id').textContent;
  return await fetch(`/testing_system/tests/${test_id}/ranges/${newRange.id}/`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(newRange)
  })
}
