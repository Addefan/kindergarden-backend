export function checkRangesIntersection (score_from, score_to, ranges) {
    for (const existingRange of ranges) {
        // Проверяем, есть ли пересечение
        if (
            Number(score_from) <= existingRange.score_to &&
            Number(score_to) >= existingRange.score_from
        ) {
            return true;
        }
    }
    return false
}
// module.exports = checkRangesIntersection; (uncomment for check tests)