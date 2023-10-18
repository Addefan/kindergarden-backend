import {useEffect, useState} from "react";
import axios from "axios";

export const useAvailableTimes = () => {
    const urlAvailableTimes = ''
    const [result, setResult] = useState()

    useEffect(() => {
        const fetchData = async () => {
            const headers = {
                'Content-Type': 'application/json',
                'accept': 'application/json',
            }
            try {
                const response = await axios(
                    {
                        method: 'get',
                        url: urlAvailableTimes,
                        headers
                    }
                )
                setResult(response.data)
            }
            catch (e) {
                console.log(e)
            }
        }
        fetchData()
    }, [urlAvailableTimes]);

    return {result}
}