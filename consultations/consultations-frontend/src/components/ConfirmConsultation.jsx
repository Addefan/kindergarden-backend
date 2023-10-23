import {useSelector} from "react-redux";

const ConfirmConsultation = ({info}) => {
    const specialistsNames = useSelector(state => state.consultationInfo.specialists)
    const date = new Date(info.start_time).getDate()
    const month = new Date(info.start_time).toLocaleString('default', { month: 'long' });
    const hours = new Date(info.start_time).getHours()
    const minutes = new Date(info.start_time).getMinutes()

    return (
        <div>
            <span>Вы подтверждаете запись на консультацию
                к специалисту <strong>{specialistsNames[info.specialist].first_name} {specialistsNames[info.specialist].last_name}
                </strong> на <strong>{month} {date}</strong> в <strong>{hours}:{minutes.toString().padStart(2, '0')}?</strong>
            </span>
        </div>
    )
}
export default ConfirmConsultation