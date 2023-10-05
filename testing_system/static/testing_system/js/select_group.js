const selectGroup = document.querySelector(".select-group");
const redirectButton = document.querySelector(".btn-select-group");
let currentGroup;
let currentChild;
let currentTest;

selectGroup.addEventListener("change", () => {
    if (location.href.includes("select_group")) {
         currentGroup = selectGroup.value;
    }  else {
        console.log('');
        currentChild = selectGroup.value;
    }
});

redirectButton.addEventListener("click", (e) => {
    e.preventDefault();
    const queryParams = new URLSearchParams(window.location.search);
    currentGroup = currentGroup ?? queryParams.get("group");
    currentTest = queryParams.get("test");

    if (location.href.includes("select_group")) {
        location.href = location.href.split("?")[0].replace("group", "child")
        + `?test=${currentTest}&group=${currentGroup}`;
    } else {
        location.href = location.href.split("?")[0].replace("select_child", "run_test")
        + `${currentTest}/` + `?child_id=${currentChild}`;
    }
})