let selectGroup = document.querySelector(".select-group");
let redirectButton = document.querySelector(".btn-select-group");
let currentGroup;

selectGroup.addEventListener("change", () => {
    currentGroup = selectGroup.value;
})

redirectButton.addEventListener("click", () => {
    if (!currentGroup) {
        return;
    }

    location.href = `testing_system/select_user/?group=${currentGroup}`;
})