// import {useEffect, useState} from "react";
// import axios from "axios";
//
// export const useAvailableTimes = () => {
//     const urlAvailableTimes = 'https://ds.ya.uenv.ru/api/v1/consultations/availableTimes'
//     const [result, setResult] = useState([])
//     const [isLoading, setLoading] = useState(true)
//     const [isError, setError] = useState(false)
//
//     useEffect(() => {
//         const fetchData = async () => {
//             setLoading(true)
//             const headers = {
//                 'Content-Type': 'application/json',
//                 'accept': 'application/json',
//                 'Authorization': 'Token 10686067dce929fa077791ca410fc0f8783d9892'
//             }
//             try {
//                 const response = await axios(
//                     {
//                         method: 'get',
//                         url: urlAvailableTimes,
//                         headers
//                     }
//                 )
//                 setResult(response.data);
//             }
//             catch (e) {
//                 console.log(e)
//             }
//             setLoading(false)
//         }
//         fetchData()
//     }, [urlAvailableTimes]);
//
//     return {info: result, isLoading, isError}
// }