// Тесты с использованием Vitest
import { expect, test } from 'vitest'
import {checkRangesIntersection} from "../utils/checkRangesIntersection.js";

test('Проверка добавления диапазона без пересечения', () => {
    const existingRanges = [{score_from: 0, score_to: 10}, {score_from: 20, score_to: 30}];
    const newRange = {score_from: 12, score_to: 15};

    const result = checkRangesIntersection(newRange.score_from, newRange.score_to, existingRanges);

    expect(result).toBe(false);
});

test('Проверка добавления диапазона спересечение слева', () => {
    const existingRanges = [{score_from: 3, score_to: 6}, {score_from: 20, score_to: 30}];
    const newRange = {score_from: 1, score_to: 5};

    const result = checkRangesIntersection(newRange.score_from, newRange.score_to, existingRanges);

    expect(result).toBe(true);
});

test('Проверка добавления диапазона с пересечением справа', () => {
    const existingRanges = [{score_from: 0, score_to: 10}, {score_from: 20, score_to: 30}];
    const newRange = {score_from: 25, score_to: 35};

    const result = checkRangesIntersection(newRange.score_from, newRange.score_to, existingRanges);

    expect(result).toBe(true);
});
test('Проверка добавления диапазона с вложенным пересечением', () => {
    const existingRanges = [{score_from: 0, score_to: 10}, {score_from: 20, score_to: 30}];
    const newRange = {score_from: 25, score_to: 28};

    const result = checkRangesIntersection(newRange.score_from, newRange.score_to, existingRanges);

    expect(result).toBe(true);
});