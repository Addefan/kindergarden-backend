import {useEffect, useState} from "react";

export async function fetchQuestions() {
    const response = await fetch("http://localhost:8000/questions", {
        method: "GET"
    });
    return await response.json();
}

export function useQuestions() {
    const [isLoading, setIsLoading] = useState(false);
    const [questions, setQuestions] = useState([]);

    useEffect(() => {
        setIsLoading(true);
        fetchQuestions().then(data => {
            setQuestions(data);
            setIsLoading(false);
        });
    }, []);

    return [questions, isLoading];
}
