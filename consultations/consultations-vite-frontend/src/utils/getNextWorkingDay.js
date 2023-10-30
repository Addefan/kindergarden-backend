export function getNextWorkingDay (defaultDate) {
    return new Date().getDay() === 5
        ? defaultDate + 2
        : new Date().getDay() === 6
            ? defaultDate + 1
            : defaultDate
}