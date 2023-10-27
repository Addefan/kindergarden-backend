export function checkRangesIntersection (score_from, score_to, ranges) {
    for (const existingRange of ranges) {
        // Проверяем, есть ли пересечение
        if (score_from === score_to) {
            return false
        }
        if (
            Number(score_from) <= existingRange.score_to &&
            Number(score_to) >= existingRange.score_from
        ) {
            return true;
        }
    }
    return false
}
export function checkForDuplicateRanges(scoreFrom, scoreTo, ranges) {
    return ranges.some((range) => {
        return (
            range.score_from === Number(scoreFrom) &&
            range.score_to === Number(scoreTo)
        );
    });
}
export function checkForPositiveValue(score_from, score_to){
    return Number(score_from) >= 0 && Number(score_to) > 0;
}
export function checkForRightPosition(score_from, score_to){
    return Number(score_from) < Number(score_to)
}