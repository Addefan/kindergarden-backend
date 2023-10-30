import {useSelector} from "react-redux";

const ConfirmConsultation = ({info}) => {
    const specialistsNames = useSelector(state => state.consultationInfo.specialists)
    const dateTime = new Date(info.start_time)
    const date = dateTime.getDate()
    const consultationTime = dateTime.toLocaleString('default',
        { day: 'numeric', month: 'long', hour: 'numeric', minute: 'numeric' })

    return (
        <div>
            <span>Вы подтверждаете запись на консультацию
                к специалисту <strong>{specialistsNames[info.specialist].first_name} {specialistsNames[info.specialist].last_name} - {consultationTime}?</strong>
            </span>
        </div>
    )
}
export default ConfirmConsultation