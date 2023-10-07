const button = document.getElementById('submit-button');

button.addEventListener('click', function (event) {
    setTimeout(function () {
        event.target.disabled = true;
    }, 0);
});